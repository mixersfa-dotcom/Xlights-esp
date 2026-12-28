#pragma once
// PixelCtl8: Bildschirmseiten fuer 128x64-OLED. Ohne Arduino-Abhaengigkeit, damit sie sich am PC rendern lassen (firmware/sim).
#include <stdint.h>
#include <stdio.h>
#include <string.h>

namespace pc8 {

enum Lang : uint8_t { DE = 0, EN = 1 };
enum Page : uint8_t { P_NET = 0, P_SHOW, P_POWER, P_SYS, P_COUNT };
enum Net : uint8_t { NET_NONE = 0, NET_LAN, NET_WIFI, NET_AP };
enum Feed : uint8_t { FEED_OFF = 0, FEED_5V, FEED_12V, FEED_ODD };

struct Data {
  Lang lang = DE;
  Net net = NET_NONE;
  char host[40] = "", ip[16] = "", source[24] = "", sender[16] = "", version[20] = "";
  bool live = false;          // Livedaten (FPP, xLights ...) kommen an
  uint16_t fps = 0, pixels = 0;
  float volt[2] = {0, 0};     // Einspeisung A, B
  bool warnFeeds = true;
  uint8_t briPct = 0;
  uint32_t uptimeS = 0, heapKB = 0;
};

inline const char *tr(const Data &d, const char *de, const char *en) { return d.lang == DE ? de : en; }

// Messwert -> Zustand. Grenzen: 5 V +/-10 %, 12 V +/-10 %
inline Feed feedState(float v) {
  if (v < 3.0f) return FEED_OFF;
  if (v >= 4.5f && v <= 5.5f) return FEED_5V;
  if (v >= 10.8f && v <= 13.2f) return FEED_12V;
  return FEED_ODD;
}

// Wichtigste Meldung oder nullptr
inline const char *alert(const Data &d) {
  if (d.warnFeeds) {
    Feed a = feedState(d.volt[0]), b = feedState(d.volt[1]);
    if (a == FEED_OFF && b == FEED_OFF) return tr(d, "Keine Einspeisung", "No power input");
    if (a == FEED_OFF) return tr(d, "Einspeisung A aus", "Input A is off");
    if (b == FEED_OFF) return tr(d, "Einspeisung B aus", "Input B is off");
    if (a == FEED_ODD || b == FEED_ODD) return tr(d, "Spannung prüfen", "Check voltage");
    if (a != b) return tr(d, "A und B ungleich!", "A and B differ!");
  }
  if (d.net == NET_NONE) return tr(d, "Kein Netzwerk", "No network");
  return nullptr;
}

inline void fmtVolt(const Data &d, float v, char *out, size_t n) {
  int t = (int)(v * 10.0f + 0.5f);
  snprintf(out, n, "%d%c%d V", t / 10, d.lang == DE ? ',' : '.', t % 10);
}

inline void right(u8g2_t *u, int y, const char *s) { u8g2_DrawUTF8(u, 126 - u8g2_GetUTF8Width(u, s), y, s); }
inline void center(u8g2_t *u, int y, const char *s) { u8g2_DrawUTF8(u, (128 - u8g2_GetUTF8Width(u, s)) / 2, y, s); }

// Groesste Schrift, die in die Breite passt
inline void fit(u8g2_t *u, const char *s) {
  u8g2_SetFont(u, u8g2_font_helvB12_tf);
  if (u8g2_GetUTF8Width(u, s) > 126) u8g2_SetFont(u, u8g2_font_helvB08_tf);
}

inline void draw(u8g2_t *u, const Data &d, uint8_t page) {
  char b[48];
  u8g2_ClearBuffer(u);
  u8g2_SetFontMode(u, 1);
  u8g2_SetDrawColor(u, 1);

  // Kopfzeile
  static const char *const T[2][P_COUNT] = {{"Netzwerk", "Show", "Strom", "System"}, {"Network", "Show", "Power", "System"}};
  u8g2_DrawBox(u, 0, 0, 128, 12);
  u8g2_SetDrawColor(u, 0);
  u8g2_SetFont(u, u8g2_font_helvB08_tf);
  u8g2_DrawUTF8(u, 3, 10, T[d.lang][page]);
  for (uint8_t i = 0; i < P_COUNT; i++) {
    if (i == page) u8g2_DrawBox(u, 97 + 8 * i, 4, 5, 5);
    else u8g2_DrawFrame(u, 97 + 8 * i, 4, 5, 5);
  }
  u8g2_SetDrawColor(u, 1);

  const char *foot = nullptr;
  char footBuf[40];
  switch (page) {
    case P_NET:
      u8g2_SetFont(u, u8g2_font_helvR08_tf);
      if (u8g2_GetUTF8Width(u, d.host) <= 126) center(u, 24, d.host);
      else u8g2_DrawUTF8(u, 1, 24, d.host);     // zu lang: Anfang zeigen
      if (d.net == NET_NONE) { fit(u, "---"); center(u, 42, "---"); }
      else { fit(u, d.ip); center(u, 42, d.ip); }
      foot = d.net == NET_LAN ? tr(d, "LAN verbunden", "LAN connected") : d.net == NET_WIFI ? tr(d, "WLAN verbunden", "Wi-Fi connected")
           : d.net == NET_AP ? tr(d, "Eigenes WLAN aktiv", "Access point active") : tr(d, "Kein Netzwerk", "No network");
      break;
    case P_SHOW:
      fit(u, d.source); center(u, 28, d.source);
      u8g2_SetFont(u, u8g2_font_helvR08_tf);
      if (d.live && d.sender[0]) { snprintf(b, sizeof b, "%s %s", tr(d, "von", "from"), d.sender); center(u, 42, b); }
      else if (!d.live) center(u, 42, tr(d, "keine Live-Daten", "no live data"));
      snprintf(footBuf, sizeof footBuf, "%u %s   %u Pixel%s", d.fps, tr(d, "B/s", "FPS"), d.pixels, d.lang == EN ? "s" : "");
      foot = footBuf;
      break;
    case P_POWER:
      for (uint8_t i = 0; i < 2; i++) {
        int y = 28 + 17 * i;
        Feed f = feedState(d.volt[i]);
        u8g2_SetFont(u, u8g2_font_helvB12_tf);
        u8g2_DrawUTF8(u, 2, y, i ? "B" : "A");
        if (f == FEED_OFF) snprintf(b, sizeof b, "--"); else fmtVolt(d, d.volt[i], b, sizeof b);
        u8g2_DrawUTF8(u, 24, y, b);
        u8g2_SetFont(u, u8g2_font_helvR08_tf);
        right(u, y, f == FEED_OFF ? tr(d, "aus", "off") : f == FEED_ODD ? tr(d, "prüfen", "check") : "OK");
      }
      foot = (feedState(d.volt[0]) == FEED_12V || feedState(d.volt[1]) == FEED_12V) ? tr(d, "Betrieb mit 12 V", "Running on 12 V") : tr(d, "Betrieb mit 5 V", "Running on 5 V");
      break;
    default: {
      uint32_t m = d.uptimeS / 60;
      u8g2_SetFont(u, u8g2_font_helvR08_tf);
      u8g2_DrawUTF8(u, 2, 23, tr(d, "Laufzeit", "Uptime"));
      snprintf(b, sizeof b, "%lu %s %02lu:%02lu", (unsigned long)(m / 1440), d.lang == DE ? "T" : "d", (unsigned long)(m / 60 % 24), (unsigned long)(m % 60));
      right(u, 23, b);
      u8g2_DrawUTF8(u, 2, 35, tr(d, "Helligkeit", "Brightness"));
      snprintf(b, sizeof b, "%u %%", d.briPct); right(u, 35, b);
      u8g2_DrawUTF8(u, 2, 47, tr(d, "Speicher frei", "Free memory"));
      snprintf(b, sizeof b, "%lu KB", (unsigned long)d.heapKB); right(u, 47, b);
      snprintf(footBuf, sizeof footBuf, "WLED %s", d.version);
      foot = footBuf;
    }
  }

  // Fusszeile: Meldung hat Vorrang und wird invertiert
  const char *a = alert(d);
  u8g2_SetFont(u, u8g2_font_helvB08_tf);
  if (a) { u8g2_DrawBox(u, 0, 52, 128, 12); u8g2_SetDrawColor(u, 0); center(u, 62, a); u8g2_SetDrawColor(u, 1); }
  else { u8g2_DrawHLine(u, 0, 51, 128); if (foot) center(u, 62, foot); }
}

}  // namespace pc8
