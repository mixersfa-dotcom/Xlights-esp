// Rendert die OLED-Seiten am PC mit der echten u8g2-Bibliothek (gleicher Zeichencode wie auf dem ESP32)
extern "C" {
#include "u8g2.h"
}
#include "../pixelctl8_display/pixelctl8_screens.h"
static uint8_t cb(u8x8_t *, uint8_t, uint8_t, void *) { return 1; }
static void save(u8g2_t *u, const char *fn) {
  FILE *f = fopen(fn, "wb"); fprintf(f, "P5\n128 64\n255\n");
  uint8_t *p = u8g2_GetBufferPtr(u);
  for (int y = 0; y < 64; y++) for (int x = 0; x < 128; x++) fputc(p[(y / 8) * 128 + x] >> (y & 7) & 1 ? 255 : 0, f);
  fclose(f);
}
int main() {
  u8g2_t u; u8g2_Setup_ssd1306_i2c_128x64_noname_f(&u, U8G2_R0, cb, cb);
  pc8::Data d; d.net = pc8::NET_LAN; strcpy(d.host, "pixelctl8-a.local"); strcpy(d.ip, "192.168.178.151");
  strcpy(d.source, "DDP"); strcpy(d.sender, "192.168.178.50"); strcpy(d.version, "16.1.0"); d.live = true; d.fps = 40; d.pixels = 4000;
  d.volt[0] = 12.1f; d.volt[1] = 12.0f; d.briPct = 80; d.uptimeS = 3 * 86400 + 4 * 3600 + 720; d.heapKB = 148;
  char fn[40];
  for (int l = 0; l < 2; l++) { d.lang = (pc8::Lang)l; for (int p = 0; p < pc8::P_COUNT; p++) { pc8::draw(&u, d, p); snprintf(fn, sizeof fn, "%s_%d.pgm", l ? "en" : "de", p); save(&u, fn); } }
  d.lang = pc8::DE; d.volt[1] = 0; pc8::draw(&u, d, pc8::P_POWER); save(&u, "warn_1.pgm");
  d.volt[0] = 5.1f; d.volt[1] = 12.0f; pc8::draw(&u, d, pc8::P_POWER); save(&u, "warn_2.pgm");
  d.volt[0] = 12.0f; d.net = pc8::NET_NONE; pc8::draw(&u, d, pc8::P_NET); save(&u, "warn_3.pgm");
  strcpy(d.ip, "255.255.255.255"); d.net = pc8::NET_WIFI; strcpy(d.host, "pixelctl8-ganz-langer-name-vorne.local"); pc8::draw(&u, d, pc8::P_NET); save(&u, "warn_4.pgm");
  // Grenzwerte
  using namespace pc8; int bad = 0;
  struct { float v; Feed f; } T[] = {{0, FEED_OFF}, {2.9f, FEED_OFF}, {4.0f, FEED_ODD}, {5.0f, FEED_5V}, {5.6f, FEED_ODD}, {10.5f, FEED_ODD}, {12.0f, FEED_12V}, {13.3f, FEED_ODD}};
  for (auto &t : T) if (feedState(t.v) != t.f) { bad++; printf("FEHLER %.1f\n", t.v); }
  puts(bad ? "FEHLER" : "Grenzwerte OK"); return bad;
}
