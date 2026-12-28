// PixelCtl8 V5 (rev 2.2): OLED, Menuetaste und Spannungsmessung als WLED-Usermod
// SDA = IO17, SCL = IO1, Taste = IO35 (nach GND), Einspeisung A = IO36, B = IO39 (Teiler 47k/10k)
#include "wled.h"
#include <U8g2lib.h>
#include <Wire.h>
#include "pixelctl8_screens.h"

#ifndef PC8_PIN_BUTTON
  #define PC8_PIN_BUTTON 35
#endif
#ifndef PC8_PIN_VA
  #define PC8_PIN_VA 36
#endif
#ifndef PC8_PIN_VB
  #define PC8_PIN_VB 39
#endif

class PixelCtl8Display : public Usermod {
  private:
    static constexpr float DIVIDER = 5.7f;      // (47k + 10k) / 10k
    static const char _name[];

    // Einstellungen
    bool enabled = true, flip = false, warnFeeds = true;
    uint8_t language = 0;                       // 0 = Deutsch, 1 = English
    uint8_t driver = 0;                         // 0 = SSD1306 (0,96"), 1 = SH1106 (1,3")
    uint16_t pageSec = 6;                       // Seitenwechsel, 0 = aus
    uint16_t offMin = 10;                       // Anzeige aus nach x Minuten, 0 = nie
    float calA = 1.0f, calB = 1.0f;

    U8G2 *u8g2 = nullptr;
    uint8_t shadow[1024];                       // zuletzt gesendeter Bildinhalt
    pc8::Data data;
    bool pinsOk = false, asleep = false, lastAlert = false;
    uint8_t page = 0, sendRow = 8;
    unsigned long lastDraw = 0, lastPage = 0, lastActive = 0, lastProbe = 0, lastSample = 0;
    bool btnRaw = false, btnDown = false, btnLong = false;
    unsigned long btnEdge = 0, btnSince = 0;

    void startDisplay() {
      lastProbe = millis();
      if (i2c_sda < 0 || i2c_scl < 0) return;
      Wire.beginTransmission(0x3C);
      if (Wire.endTransmission() != 0) return;  // nichts angesteckt, spaeter erneut versuchen
      const u8g2_cb_t *rot = flip ? U8G2_R2 : U8G2_R0;
      if (driver == 1) u8g2 = new U8G2_SH1106_128X64_NONAME_F_HW_I2C(rot, U8X8_PIN_NONE);
      else             u8g2 = new U8G2_SSD1306_128X64_NONAME_F_HW_I2C(rot, U8X8_PIN_NONE);
      if (!u8g2) return;
      u8g2->setBusClock(400000);
      u8g2->begin();
      memset(shadow, 0, sizeof(shadow));        // begin() loescht das Display
      sendRow = 8;
      lastActive = millis();
      asleep = false;
    }

    void stopDisplay() {
      if (!u8g2) return;
      u8g2->setPowerSave(1);
      delete u8g2;
      u8g2 = nullptr;
    }

    void wake() {
      lastActive = millis();
      if (asleep && u8g2) { u8g2->setPowerSave(0); asleep = false; }
    }

    void sample() {
      const uint8_t pins[2] = {PC8_PIN_VA, PC8_PIN_VB};
      for (uint8_t i = 0; i < 2; i++) {
        float v = analogReadMilliVolts(pins[i]) * 0.001f * DIVIDER * (i ? calB : calA);
        data.volt[i] += (v - data.volt[i]) * (data.volt[i] < 0.1f ? 1.0f : 0.3f);
      }
    }

    void collect() {
      data.lang = language == 1 ? pc8::EN : pc8::DE;
      data.warnFeeds = warnFeeds;
      IPAddress ip = Network.localIP();
      if (Network.isConnected()) {
        data.net = Network.isEthernet() ? pc8::NET_LAN : pc8::NET_WIFI;
      } else if (apActive) {
        data.net = pc8::NET_AP;
        ip = IPAddress(4, 3, 2, 1);
      } else data.net = pc8::NET_NONE;
      strlcpy(data.ip, ip.toString().c_str(), sizeof(data.ip));
      char host[33];
      getWLEDhostname(host, sizeof(host), true);
      snprintf_P(data.host, sizeof(data.host), PSTR("%s.local"), host);

      const char *src = "WLED";
      switch (realtimeMode) {
        case REALTIME_MODE_INACTIVE: break;
        case REALTIME_MODE_DDP:      src = "DDP"; break;
        case REALTIME_MODE_E131:     src = "E1.31 (sACN)"; break;
        case REALTIME_MODE_ARTNET:   src = "Art-Net"; break;
        case REALTIME_MODE_DMX:      src = "DMX"; break;
        default:                     src = "Live"; break;
      }
      data.live = realtimeMode != REALTIME_MODE_INACTIVE;
      strlcpy(data.source, src, sizeof(data.source));
      if (data.live && realtimeIP[0] != 0) strlcpy(data.sender, realtimeIP.toString().c_str(), sizeof(data.sender));
      else data.sender[0] = 0;
      data.fps = strip.getFps();
      data.pixels = strip.getLengthTotal();
      data.briPct = (bri * 100 + 127) / 255;
      data.uptimeS = millis() / 1000 + rolloverMillis * 4294967UL;
      data.heapKB = ESP.getFreeHeap() / 1024;
      strlcpy(data.version, versionString, sizeof(data.version));
    }

    void readButton() {
      const unsigned long now = millis();
      const bool raw = digitalRead(PC8_PIN_BUTTON) == LOW;
      if (raw != btnRaw) { btnRaw = raw; btnEdge = now; }
      if (now - btnEdge < 30) return;
      if (raw && !btnDown) {
        btnDown = true; btnSince = now;
        btnLong = asleep;                       // erster Druck weckt nur
        wake();
      } else if (raw && !btnLong && now - btnSince > 1500) {
        btnLong = true;                         // lang: Sprache umschalten und speichern
        language = language ? 0 : 1;
        configNeedsWrite = true;
        lastDraw = 0;
        wake();
      } else if (!raw && btnDown) {
        btnDown = false;
        if (!btnLong) { page = (page + 1) % pc8::P_COUNT; lastPage = now; lastDraw = 0; }
        wake();
      }
    }

  public:
    void setup() override {
      PinManagerPinType pins[3] = {{PC8_PIN_BUTTON, false}, {PC8_PIN_VA, false}, {PC8_PIN_VB, false}};
      pinsOk = PinManager::allocateMultiplePins(pins, 3, PinOwner::UM_Unspecified);
      if (pinsOk) {
        pinMode(PC8_PIN_BUTTON, INPUT);         // Pull-up sitzt auf der Platine
        analogSetPinAttenuation(PC8_PIN_VA, ADC_11db);
        analogSetPinAttenuation(PC8_PIN_VB, ADC_11db);
        sample();
      }
      if (enabled) startDisplay();
    }

    void loop() override {
      if (!enabled) return;
      const unsigned long now = millis();
      if (pinsOk) {
        readButton();
        if (now - lastSample > 250) { lastSample = now; sample(); }
      }
      if (!u8g2) { if (now - lastProbe > 10000) startDisplay(); return; }

      // Immer nur eine Bildzeile (128 Byte, ca. 3 ms) senden, damit die Show nicht ruckelt
      if (sendRow < 8) {
        uint8_t *buf = u8g2->getBufferPtr() + 128 * sendRow;
        if (memcmp(buf, shadow + 128 * sendRow, 128) != 0) {
          memcpy(shadow + 128 * sendRow, buf, 128);
          u8g2->updateDisplayArea(0, sendRow, 16, 1);
        }
        sendRow++;
        return;
      }

      if (now - lastDraw < 1000 && lastDraw != 0) return;
      lastDraw = now ? now : 1;
      collect();
      const bool al = pc8::alert(data) != nullptr;
      if (al && !lastAlert) wake();             // neue Meldung weckt die Anzeige
      lastAlert = al;
      if (!asleep && offMin && now - lastActive > offMin * 60000UL) { u8g2->setPowerSave(1); asleep = true; }
      if (asleep) return;
      if (pageSec && now - lastPage > pageSec * 1000UL) { lastPage = now; page = (page + 1) % pc8::P_COUNT; }
      pc8::draw(u8g2->getU8g2(), data, page);
      sendRow = 0;
    }

    void addToJsonInfo(JsonObject &root) override {
      if (!enabled || !pinsOk) return;
      JsonObject user = root["u"];
      if (user.isNull()) user = root.createNestedObject("u");
      for (uint8_t i = 0; i < 2; i++) {
        JsonArray a = user.createNestedArray(language ? (i ? F("Input B") : F("Input A")) : (i ? F("Einspeisung B") : F("Einspeisung A")));
        a.add(roundf(data.volt[i] * 10.0f) / 10.0f);
        a.add(F(" V"));
      }
    }

    void addToConfig(JsonObject &root) override {
      JsonObject top = root.createNestedObject(FPSTR(_name));
      top[F("enabled")] = enabled;
      top[F("language")] = language;
      top[F("display")] = driver;
      top[F("flip")] = flip;
      top[F("page-sec")] = pageSec;
      top[F("off-min")] = offMin;
      top[F("feed-warnings")] = warnFeeds;
      top[F("cal-A")] = calA;
      top[F("cal-B")] = calB;
    }

    bool readFromConfig(JsonObject &root) override {
      JsonObject top = root[FPSTR(_name)];
      const uint8_t oldDriver = driver;
      const bool oldFlip = flip;
      bool ok = !top.isNull();
      ok &= getJsonValue(top[F("enabled")], enabled);
      ok &= getJsonValue(top[F("language")], language);
      ok &= getJsonValue(top[F("display")], driver);
      ok &= getJsonValue(top[F("flip")], flip);
      ok &= getJsonValue(top[F("page-sec")], pageSec);
      ok &= getJsonValue(top[F("off-min")], offMin);
      ok &= getJsonValue(top[F("feed-warnings")], warnFeeds);
      ok &= getJsonValue(top[F("cal-A")], calA);
      ok &= getJsonValue(top[F("cal-B")], calB);
      if (language > 1) language = 0;
      if (u8g2 && (!enabled || driver != oldDriver || flip != oldFlip)) { stopDisplay(); lastProbe = millis() - 10001; }
      lastDraw = 0;
      return ok;
    }

    void appendConfigData() override {
      oappend(F("dd=addDropdown('PixelCtl8','language');addOption(dd,'Deutsch',0);addOption(dd,'English',1);"));
      oappend(F("dd=addDropdown('PixelCtl8','display');addOption(dd,'SSD1306 (0.96\")',0);addOption(dd,'SH1106 (1.3\")',1);"));
      oappend(F("addInfo('PixelCtl8:page-sec',1,'s (0 = aus / off)');"));
      oappend(F("addInfo('PixelCtl8:off-min',1,'min (0 = nie / never)');"));
    }

    uint16_t getId() override { return USERMOD_ID_UNSPECIFIED; }
};

const char PixelCtl8Display::_name[] PROGMEM = "PixelCtl8";

static PixelCtl8Display pixelctl8_display;
REGISTER_USERMOD(pixelctl8_display);
