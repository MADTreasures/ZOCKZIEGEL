// =====================================================================
//  ZOCKZIEGEL – parametrisches Gehaeuse            Einheit: Millimeter
//  OpenSCAD-Quelle fuer alle Druckteile, Teststuecke und die Montageansicht
//
//  Koordinaten der Baugruppe (so wie man das Geraet von VORN ansieht):
//     X = nach rechts, Y = nach oben, Z = von der Rueckseite (0) zur Front (T)
//  "Tiefe d" = Abstand hinter der Front-Aussenflaeche, also  Z = T - d
//
//  STL exportieren:  siehe export_stl.sh   (oder in OpenSCAD: "part" waehlen,
//  F6 druecken, als STL exportieren). mode = "print" legt das Teil druckfertig
//  aufs Druckbett, mode = "asm" laesst es an seiner Einbauposition.
//
//  Alle Bauteilmasse stammen aus Herstellerzeichnungen/-modellen; die Quelle
//  steht jeweils daneben. Mit "ANNAHME" markierte Werte bitte nachmessen.
// =====================================================================

part = "assembly"; // [assembly, exploded, paint_front, paint_back, front, back, dpad, action_button, pill_button, menu_button, lower_tray, upper_tray, spacer, speaker_pad, test_button, test_fit, test_lip, mock_display, mock_pi, mock_board, mock_pico, mock_powerboost, mock_pam, mock_battery, mock_speaker, mock_plugs]
mode = "print";    // [print, asm]
// "pcb" = eigene Hauptplatine (Ordner pcb/): Pico und Verstaerker sitzen auf der Platine.
// "lochraster" = frueherer Aufbau mit Lochrasterplatine (Pico am unteren, Verstaerker am oberen Traeger).
board_variant = "pcb"; // [pcb, lochraster]

/* [Druck und Passungen] */
tol        = 0.25;  // radiales Spiel beweglicher Teile (Tasten in ihren Oeffnungen)
fit        = 0.35;  // Spiel um eingelegte Platinen und Bauteile
btn_play   = 0.30;  // Luft zwischen Tastenkragen und Frontwand (Taster nicht vorgespannt)
insert_d   = 3.2;   // Bohrung fuer Gewindeeinsatz M2 x 4 (Ruthex RX-M2x4: 3,2 mm)
insert_len = 4.0;
selftap_d  = 1.7;   // Kernloch fuer M2-Schraube direkt in Kunststoff
m2_clear   = 2.4;   // Durchgangsloch M2
m25_clear  = 2.9;   // Durchgangsloch M2,5

/* [Gehaeuse] */
W = 83;  H = 157;  T = 33;
wall    = 2.4;   // Seitenwaende (6 Bahnen bei 0,4-mm-Duese)
face_t  = 2.0;   // Frontwand
floor_t = 2.0;   // Rueckwand
rc      = 2.5;   // Eckenradius aussen (klein = kantig wie ein Ziegel)
edge_c  = 0.8;   // Fase an Front- und Rueckkante
split_d = 14;    // Trennfuge: Frontschale reicht bis Tiefe 14
lip_h   = 2.0;   // Hoehe der umlaufenden Zunge
lip_t   = 1.1;   // Dicke der Zunge
lip_gap = 0.2;
forehead = 5.7;  // Platz ueber dem Display fuer die oberen Schraubdome

/* [Display: Waveshare 3.5inch DPI LCD, SKU 19173 – Zeichnung + STEP-Modell des Herstellers] */
dp_pcb_w = 77.01; dp_pcb_h = 64.94; dp_pcb_t = 1.6;
dp_stack = 7.6;                 // Platinenrueckseite bis Glasvorderseite
dp_glass_w = 76.6; dp_glass_h = 63.6;
dp_glass_dx = 0.15; dp_glass_dy_top = 0.15;   // Glas gegenueber Platine eingerueckt
dp_act_w = 70.68; dp_act_h = 53.36; dp_act_left = 2.96; dp_act_top = 3.02;
dp_hdr_cx = 44.62; dp_hdr_from_bottom = 3.75; dp_hdr_w = 50.9; dp_hdr_d = 5.0; dp_hdr_h = 14.1;
dp_nut_x = [15.59, 73.604]; dp_nut_from_top = 12.283; dp_nut_d = 5.5; dp_nut_h = 4.0;
dp_back_parts = 2.31;           // hoechstes Bauteil auf der Rueckseite (ohne Muttern/Stiftleiste)

/* [Raspberry Pi Zero 2 W – offizielle Masszeichnung] */
pi_w = 65; pi_h = 30;
pi_t = 1.5;         // ANNAHME: Platinendicke (nicht in der Zeichnung angegeben)
pi_hdr_base = 2.54; // ANNAHME: Kunststoffsockel der Stiftleiste
pi_sd_from_ports = 16.9; pi_sd_over = 2.3;

/* [Tastenplatine: Lochraster 2,54 mm, 50 x 70 mm, 18 x 24 Loecher] */
P = 2.54;
pb_cols = 24; pb_rows = 18;
pb_w = 70; pb_h = 50; pb_t = 1.6;
sw_h = 5.0;         // Taster 6x6 mm, Hoehe 5,0 mm ueber der Platine (Omron B3F-1020 o. baugleich)
row0_y = 79.0;      // Y der obersten Lochreihe

/* [Hauptplatine: eigene Leiterplatte (Ordner pcb/). Hauptfeld = pb_w x pb_h wie bisher, dazu ein Lappen nach unten] */
mb_tab_x0 = 10.4; mb_tab_x1 = 72.6;   // Lappen: zwischen den Eckbloecken und Seitendomen der Frontschale
mb_tab_y0 = 3.4;                      // Unterkante des Lappens (1 mm ueber der Innenwand)
mb_r = 1.0;                           // Eckenradius der Platine
mb_pico_x0 = 11.4; mb_pico_yc = 16.0; // Pico flach auf der Rueckseite: USB-Kante links, 1 mm hinter der Platinenkante
mb_pam_x0 = 17.2; mb_pam_y1 = 32.85;  // Verstaerker hochkant auf der Vorderseite: linke Kante / Oberkante
mb_pam_gap = 2.54; mb_pam_h = 3.0;    // Sockel der Stiftleiste zwischen Platine und Modul; Moduldicke inkl. Bauteile (Adafruit: 2 mm)
mb_j1_x = 8.8; mb_j1_y0 = 59.5;       // Loetaugen fuer die Litzen: Spalte am linken Rand, oberstes Auge
mb_pas_x0 = 30.0; mb_pas_y1 = 38.0; mb_pas_y2 = 35.0;   // Widerstaende/Kondensatoren: zwei Reihen unter START/SELECT

/* [Tasten] */
btn_d = 8.6;  btn_r = 1.0;  btn_out = 1.8;  flange = 1.3;  flange_t = 1.2;   // Aktionstasten: quadratisch, Kantenlaenge btn_d
dpad_arm = 9.0; dpad_span = 27.0; dpad_out = 2.5; dpad_disc = 30.0; dpad_disc_t = 1.0;
pill_l = 10.0; pill_w = 4.5; pill_out = 1.0;
menu_d = 5.5;  menu_out = 0.3;   // MENU: kleines Quadrat

/* [Lautsprecher: rund 28 mm] */
spk_d = 28.0; spk_h = 5.5; spk_x = 61.5; spk_y = 18.8;

/* [Akku: LiPo LP785060, max. 62,5 x 50,5 x 8,1 mm (Datenblatt PKCELL)] */
bat_l = 62.5; bat_w = 50.5; bat_t = 8.1;

/* [Logo] */
logo_px = 0.9; logo_depth = 0.6;

/* [Ziegelmauer-Optik] */
course_h = 11.5;   // Hoehe einer Steinschicht inkl. Fuge
joint_w  = 1.6;    // Fugenbreite
joint_d  = 0.6;    // Fugentiefe auf Front und Rueckseite (3 Schichten bei 0,2 mm)
joint_ds = 0.5;    // Fugentiefe an den Seitenwaenden
front_plain = [7]; // Schichten ohne Stossfugen: Fensterbank mit dem Schriftzug
back_plain  = [11];// Namensstein auf der Rueckseite

/* [Farben – nur fuer die Montageansicht; die Druckfarbe bestimmt das Filament] */
col_front   = "#b24a36";   // Schalen: Ziegelrot
col_back    = "#b24a36";
col_buttons = "#c9c5b6";   // Tasten: helles Moertelgrau
col_joints  = "#8f8f86";   // Fugen (ausgemalt)
col_trays   = "#e0b040";   // Traeger, Huelsen (innen, im Bild zur Unterscheidung gelb)

$fn = 48;
J = 0.2;   // Ueberlappung beim Verschmelzen von Koerpern (vermeidet hauchduenne Restflaechen)

// ------------------------------------------------------------ abgeleitet ---
Zs = T - split_d;                       // Z der Trennfuge
function z(d) = T - d;
dp_x0 = (W - dp_pcb_w) / 2;             // linke Platinenkante
dp_y1 = H - wall - forehead;            // obere Platinenkante
dp_y0 = dp_y1 - dp_pcb_h;               // untere Platinenkante
dp_d_back = face_t + dp_stack;          // Tiefe der Platinenrueckseite (9,6)
gl_x0 = dp_x0 + dp_glass_dx;  gl_y1 = dp_y1 - dp_glass_dy_top;  gl_y0 = gl_y1 - dp_glass_h;
act_x0 = gl_x0 + dp_act_left; act_y1 = gl_y1 - dp_act_top;      act_y0 = act_y1 - dp_act_h;
hdr_cx = dp_x0 + dp_hdr_cx;   hdr_cy = dp_y0 + dp_hdr_from_bottom;
nut_y  = dp_y1 - dp_nut_from_top;
pi_x0 = hdr_cx - pi_w / 2;    pi_y0 = hdr_cy - 3.5;             // Stiftleiste liegt 3,5 mm von der Pi-Kante
pi_d_top = dp_d_back + dp_hdr_h + pi_hdr_base;                  // Tiefe der Pi-Oberseite (26,24)
pi_d_bot = pi_d_top + pi_t;
sd_y = pi_y0 + pi_h - pi_sd_from_ports;
sd_d = pi_d_top - 0.9;

function col_x(c) = W / 2 + (c - (pb_cols - 1) / 2) * P;
function row_y(r) = row0_y - r * P;
pb_x0 = W / 2 - pb_w / 2;  pb_y1 = row0_y + (pb_h - (pb_rows - 1) * P) / 2;  pb_y0 = pb_y1 - pb_h;
pb_d = face_t + btn_play + flange_t + sw_h;                     // Tiefe der Platinenvorderseite (8,5)
dpad_c = [col_x(5), row_y(6)];
abxy_c = [col_x(18), row_y(6)];
R35 = 3.5 * P;                                                  // 8,89 mm: Tasterabstand von der Mitte
dpad_sw = [[-R35, 0, 0], [R35, 0, 0], [0, R35, 90], [0, -R35, 90]];
abxy_sw = dpad_sw;                                              // Y links, A rechts, X oben, B unten
sel_c  = [col_x(6.5), row_y(14)];
menu_c = [col_x(11.5), row_y(14)];
sta_c  = [col_x(16.5), row_y(14)];
slide_c = [col_x(4), row_y(17)];
pb_holes = [[col_x(0), row_y(0)], [col_x(23), row_y(0)], [col_x(0), row_y(17)], [col_x(23), row_y(17)]];

case_screws = [[6, 6], [W - 6, 6], [6, H - 3.9], [W - 6, H - 3.9]];
tray_side_boss = [[5.5, 28.5], [W - 5.5, 28.5]];
ut_boss = [[16, H - 4.8], [W - 16, H - 4.8]];

// unterer Traeger (Akku + Pico)
lt_d0 = 16.0; lt_t = 2.0;                 // Platte von Tiefe 16 bis 18
bat_pocket = [bat_l + 1.5, bat_w + 1.5];  // Innenmass der Akkuwanne
bat_x0 = W / 2 - bat_pocket[0] / 2;  bat_y0 = 30.3;
bat_wall_h = 9.0;
pico = [51, 21];  pico_x0 = 16;  pico_y0 = 5.5;  pico_stand = 3.5;
pico_holes = [[2.0, 4.8], [2.0, 16.2], [49.0, 4.8], [49.0, 16.2]];   // Pico-Datenblatt Abb. 3: 4 x 2,1 mm, 2 mm / 4,8 mm vom Rand

// oberer Traeger (PowerBoost + Verstaerker), haengt an den Display-Muttern
ut_d0 = dp_d_back + dp_nut_h;  ut_t = 1.6;  ut_preload = 0.2;
pbst = [36.07, 22.86];                    // Adafruit PowerBoost 1000C Rev B (Eagle-Datei)
pbst_x0 = wall + 0.5;  pbst_y1 = dp_y1 - 0.54;  pbst_stand = 3.0;
pbst_holes = [[2.54, 2.54], [2.54, 20.32]];
pbst_usb_y = 11.43;  pbst_jst_x = 10.67;
pam = [24.13, 15.24];                     // Adafruit PAM8302A (Eagle-Datei)
pam_x0 = 54;  pam_y1 = 136.24;  pam_stand = 2.2;
pam_holes = [[21.59, 2.29], [21.59, 12.95]];
usb_d = ut_d0 + ut_t + pbst_stand + 1.6 + 1.3;   // Tiefe der Micro-USB-Mitte

echo(str("Display-Fenster X ", act_x0, "..", act_x0 + dp_act_w, "  Y ", act_y0, "..", act_y1));
echo(str("Pi Zero: X ", pi_x0, "..", pi_x0 + pi_w, "  Y ", pi_y0, "..", pi_y0 + pi_h, "  Tiefe ", pi_d_top, "..", pi_d_bot));
echo(str("Tastenplatine: X ", pb_x0, "..", pb_x0 + pb_w, "  Y ", pb_y0, "..", pb_y1, "  Tiefe ", pb_d));
echo(str("Steuerkreuz-Mitte ", dpad_c, "  ABXY-Mitte ", abxy_c, "  microSD Y ", sd_y, " Z ", z(sd_d), "  USB Y ", pbst_y1 - pbst_usb_y, " Z ", z(usb_d)));

// ---------------------------------------------------------- Grundformen ---
module outline(inset = 0) {
  offset(delta = -inset) translate([rc, rc]) offset(r = rc) square([W - 2 * rc, H - 2 * rc]);
}
module slab(z0, z1, inset = 0) { translate([0, 0, z0]) linear_extrude(z1 - z0) outline(inset); }
// Kantenfase: Pyramidenstumpf aus vier ebenen 45-Grad-Flaechen; wird mit dem
// Gehaeusekoerper geschnitten. z1 = Hoehe der Aussenflaeche, up = true: Fase an
// der Oberkante (Front), false: an der Unterkante (Rueckseite).
module chamfer_frustum(z1, c, up = true) {
  e = 10;
  translate([W / 2, H / 2, up ? z1 - c - e : z1 + c + e]) mirror([0, 0, up ? 0 : 1])
    linear_extrude(c + e, scale = [(W / 2 - c) / (W / 2 + e), (H / 2 - c) / (H / 2 + e)], slices = 1)
      square([W + 2 * e, H + 2 * e], center = true);
}
module at(p) { translate([p[0], p[1], 0]) children(); }
module rsq2d(a, b, r) { offset(r = r) square([a - 2 * r, b - 2 * r], center = true); }   // Rechteck mit runden Ecken
module pill2d(l, w) { rsq2d(l, w, 0.8); }          // START/SELECT: kleine "Ziegel"
module btn2d() { rsq2d(btn_d, btn_d, btn_r); }     // A/B/X/Y
module menu2d() { rsq2d(menu_d, menu_d, 0.8); }
// Kragen der Aktionstasten: Quadrat mit abgeschraegten Ecken, damit sich die vier Nachbarn nicht beruehren
module btn_flange2d() {
  h = btn_d + 2 * flange;
  intersection() { square(h, center = true); rotate(45) square((h - 3.0) * sqrt(2), center = true); }
}
module cross2d(span, arm, r = 0.6) {
  offset(r = r) offset(delta = -r) union() { square([span, arm], center = true); square([arm, span], center = true); }
}
// Grundrisse fuer Dome, die mit der Wand verschmelzen (stumpfer Uebergang statt
// flach auslaufender Kreisboegen – das ergibt saubere Flaechen und mehr Halt)
module corner2d(p, r) {      // Eckblock: fuellt die Gehaeuseecke, innen abgerundet
  intersection() {
    outline(wall - J);
    hull() {
      at(p) circle(r);
      translate([p[0] < W / 2 ? 0 : W - wall, p[1] - r]) square([wall, 2 * r]);
      translate([p[0] - r, p[1] < H / 2 ? 0 : H - wall]) square([2 * r, wall]);
    }
  }
}
module side2d(p, r) { hull() { at(p) circle(r); translate([p[0] < W / 2 ? wall - J : W - wall, p[1] - r]) square([J, 2 * r]); } }
module top2d(p, r)  { hull() { at(p) circle(r); translate([p[0] - r, H - wall]) square([2 * r, J]); } }
// Dom auf der Innenseite der Frontwand; Oberkante bei Tiefe d_top, Sackloch von dort.
// Ohne Kindobjekt: runder, frei stehender Dom. Mit 2D-Kindobjekt: dessen Grundriss.
module front_boss(p, d_top, od = 6.4, hole = insert_d, hole_len = insert_len + 1.2) {
  difference() {
    translate([0, 0, z(d_top)]) linear_extrude(d_top - face_t + J) { if ($children > 0) children(); else at(p) circle(d = od); }
    at(p) translate([0, 0, z(d_top) - 0.01]) cylinder(d = hole, h = hole_len);
  }
}

// ---------------------------------------------------------- Ziegelmauer ---
// Laeuferverband: zwei Steine je Schicht, jede zweite Schicht um einen halben
// Stein versetzt. Die Fugen sind Nuten; alle Nuten liegen so, dass sie ohne
// Stuetzen druckbar sind (auf Front/Rueckseite 1,6 mm breit = kurze Bruecke,
// an den Seitenwaenden laufen sie in Druckrichtung senkrecht).
n_courses = floor(H / course_h);                       // Anzahl der Lagerfugen
function course_joints(k) = (k % 2 == 0) ? [W / 2] : [W / 4, 3 * W / 4];
module bond2d(plain = []) {
  for (k = [1 : n_courses]) translate([-2, k * course_h - joint_w / 2]) square([W + 4, joint_w]);
  for (k = [0 : n_courses]) if (len(search(k, plain)) == 0) {
    y0 = (k == 0) ? -2 : k * course_h;
    y1 = (k == n_courses) ? H + 2 : (k + 1) * course_h;
    for (x = course_joints(k)) translate([x - joint_w / 2, y0]) square([joint_w, y1 - y0]);
  }
}
// Bereiche der Front, in denen keine Fuge verlaufen darf (Fenster, Tasten, Lautsprecher)
module front_keepout2d() {
  m = 1.6;
  translate([act_x0 - 1.5 - m, act_y0 - 1.5 - m]) square([dp_act_w + 3 + 2 * m, dp_act_h + 3 + 2 * m]);
  // je Tastengruppe EINE glatte, rechteckige Flaeche, damit keine Fugenreste zwischen den Tasten stehen bleiben
  at(dpad_c) square(dpad_span + 2 * (m + tol), center = true);
  at(abxy_c) square(2 * R35 + btn_d + 2 * (m + tol), center = true);
  offset(delta = m + tol) hull() { for (p = [sel_c, sta_c]) at(p) pill2d(pill_l, pill_w); at(menu_c) menu2d(); }
  at(slide_c) square([11.6 + 2 * m, 7.6 + 2 * m], center = true);
  at([spk_x, spk_y]) circle(r = 13.2);
}
led_pos = [[9.78, 1.14], [6.22, 1.14], [5.43, 20.86]];   // Leuchtdioden der Ladeplatine: Laden, Voll, Akku leer
module back_keepout2d() {
  for (p = case_screws) at(p) circle(r = 3.8);
  for (l = led_pos) translate([pbst_x0 + l[0], pbst_y1 - l[1]]) circle(r = 2.0);
}
module front_joints2d() { difference() { bond2d(front_plain); front_keepout2d(); } }
module back_joints2d()  { difference() { bond2d(back_plain);  back_keepout2d();  } }
// Fugen an den vier Seitenwaenden; d0..d1 = Tiefenbereich ab Aussenflaeche, z0..z1 = Hoehenbereich
// Die Seitenfugen sind je Flanke 0,1 mm schmaler als die Fugen auf Front/Rueckseite:
// so fallen an den Kanten keine Flaechen exakt aufeinander (saubere Netze).
module side_joints(z0, z1, d0, d1) {
  w = joint_w - 0.2;
  difference() {
    union() {
      for (k = [1 : n_courses]) for (right = [0, 1])
        translate([right ? W - d1 : d0, k * course_h - w / 2, z0]) cube([d1 - d0, w, z1 - z0]);
      for (x = course_joints(0)) translate([x - w / 2, d0, z0]) cube([w, d1 - d0, z1 - z0]);
      for (x = course_joints(n_courses)) translate([x - w / 2, H - d1, z0]) cube([w, d1 - d0, z1 - z0]);
    }
    // nicht durch den microSD-Schlitz (rechts) und die Ladebuchse (links)
    translate([W - 3, sd_y - 9.5, z(sd_d) - 4.5]) cube([6, 19, 9]);
    translate([-3, pbst_y1 - pbst_usb_y - 7.5, z(usb_d) - 5.5]) cube([6, 15, 30]);
  }
}
side_z_back = 16.5;       // Rueckschale: Seitenfugen enden unter dem duennwandigen Falz
// "Farbe": duenne Koerper am Fugengrund – nur fuer die Bilder (graue Fugen), NICHT drucken
module paint_front() {
  intersection() { slab(Zs, T, 0.3); union() {
    translate([0, 0, T - joint_d + 0.03]) linear_extrude(0.17) front_joints2d();
    side_joints(Zs + 0.2, T - edge_c - 0.4, joint_ds - 0.2, joint_ds - 0.03);
  } }
}
module paint_back() {
  intersection() { slab(0, Zs, 0.3); union() {
    translate([0, 0, joint_d - 0.2]) linear_extrude(0.17) difference() { back_joints2d(); vents2d(0.3); }
    side_joints(edge_c + 0.4, side_z_back - 0.2, joint_ds - 0.2, joint_ds - 0.03);
  } }
}
// offene Fugen hinter dem Pi = Lueftungsschlitze (wie offene Stossfugen einer Klinkerfassade)
module vents2d(grow = 0) {
  for (k = [8, 9, 10]) for (seg = [[22.5, 39.5], [43.5, 64.5]])
    translate([seg[0] - grow, k * course_h - joint_w / 2 - grow]) square([seg[1] - seg[0] + 2 * grow, joint_w + 2 * grow]);
}

// ------------------------------------------------------------- Pixel-Logo ---
// Eigene 5x7-Pixelschrift: unabhaengig von installierten Schriftarten.
GLYPH = [
  ["Z", ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"]],
  ["O", [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."]],
  ["C", [".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."]],
  ["K", ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"]],
  ["I", ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"]],
  ["E", ["#####", "#....", "#....", "####.", "#....", "#....", "#####"]],
  ["G", [".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".###."]],
  ["L", ["#....", "#....", "#....", "#....", "#....", "#....", "#####"]],
];
function glyph(ch) = [for (g = GLYPH) if (g[0] == ch) g[1]][0];
module pixel_text2d(txt, px) {
  ov = 0.06;   // kleine Ueberlappung: diagonal benachbarte Pixel verschmelzen sauber
  for (i = [0 : len(txt) - 1]) for (r = [0 : 6]) for (c = [0 : 4])
    if (glyph(txt[i])[r][c] == "#")
      translate([(i * 6 + c) * px - ov, (6 - r) * px - ov]) square(px + 2 * ov);
}
function pixel_text_w(txt, px) = (len(txt) * 6 - 1) * px;

// =============================================================== FRONT ===
module front_shell() {
  difference() {
    union() {
      // Schale: Aussenkoerper mit Fase an der Frontkante, innen hohl
      difference() {
        union() {
          slab(Zs, T - 4);
          intersection() { slab(T - 4 - J, T); chamfer_frustum(T, edge_c, true); }   // vorderer Teil mit Fase
        }
        slab(Zs - 1, T - face_t, wall);
      }
      // umlaufende Zunge, greift in die Rueckschale
      difference() { slab(Zs - lip_h + lip_gap, Zs, wall - lip_t); slab(Zs - lip_h - 1, Zs + 1, wall); }
      // Dome: Tastenplatine, Traeger, Gehaeuseschrauben
      for (p = pb_holes) front_boss(p, pb_d);
      for (p = tray_side_boss) front_boss(p, lt_d0) side2d(p, 2.9);
      for (p = ut_boss) front_boss(p, ut_d0 - ut_preload) top2d(p, 2.9);
      for (p = case_screws) front_boss(p, split_d) corner2d(p, 3.4);
      // Anschlagrippen fuer die Displayplatine (unten ausserhalb der Tastenplatine, oben am Rand)
      for (x = [wall - J, W - wall - 3.4])
        translate([x, dp_y0 - fit - 1.2, z(dp_d_back)]) cube([3.4 + J, 1.2, dp_d_back - face_t + J]);
      for (x = [27, 54])
        translate([x, dp_y1 + fit, z(dp_d_back)]) cube([2, H - wall - dp_y1 - fit + J, dp_d_back - face_t + J]);
      // Ring fuer den Lautsprecher
      at([spk_x, spk_y]) translate([0, 0, z(face_t + 3)]) difference() {
        cylinder(d = spk_d + 2 * fit + 2.4, h = 3 + J);
        translate([0, 0, -1]) cylinder(d = spk_d + 2 * fit, h = 5);
        translate([-3, 0, -1]) cube([6, spk_d, 5]);      // Luecke fuer die Litzen (nach oben)
      }
    }
    // --- Oeffnungen in der Frontwand ---
    // Displayfenster mit Fase nach aussen
    wm = 0.5;
    translate([act_x0 - wm, act_y0 - wm, T - face_t - 1]) cube([dp_act_w + 2 * wm, dp_act_h + 2 * wm, face_t + 2]);
    hull() {
      translate([act_x0 - wm, act_y0 - wm, T - 1.0]) cube([dp_act_w + 2 * wm, dp_act_h + 2 * wm, 0.01]);
      translate([act_x0 - wm - 1 - J, act_y0 - wm - 1 - J, T + J]) cube([dp_act_w + 2 * wm + 2 + 2 * J, dp_act_h + 2 * wm + 2 + 2 * J, 0.01]);
    }
    // Steuerkreuz
    at(dpad_c) translate([0, 0, T - face_t - 1]) linear_extrude(face_t + 2) offset(delta = tol) cross2d(dpad_span, dpad_arm);
    // A/B/X/Y
    for (s = abxy_sw) at(abxy_c) translate([s[0], s[1], T - face_t - 1]) linear_extrude(face_t + 2) offset(r = tol) btn2d();
    // START / SELECT / MENU
    for (p = [sel_c, sta_c]) at(p) translate([0, 0, T - face_t - 1]) linear_extrude(face_t + 2) offset(r = tol) pill2d(pill_l, pill_w);
    at(menu_c) translate([0, 0, T - face_t - 1]) linear_extrude(face_t + 2) offset(r = tol) menu2d();
    // Schiebeschalter: Schlitz + flache Fingermulde
    at(slide_c) {
      translate([-2.4, -1.1, T - face_t - 1]) cube([4.8, 2.2, face_t + 2]);
      hull() {
        translate([-5, -3, T - 0.8]) cube([10, 6, 0.01]);
        translate([-5.8 - J, -3.8 - J, T + J]) cube([11.6 + 2 * J, 7.6 + 2 * J, 0.01]);
      }
    }
    // Lautsprechergitter: Schlitze im Mauerverband (jede zweite Reihe versetzt)
    at([spk_x, spk_y]) for (i = [-3 : 3]) for (j = [-2 : 2]) {
      x = j * 6.6 + (abs(i) % 2) * 3.3; y = i * 3.2;
      if (norm([abs(x) + 2.5, abs(y) + 0.8]) <= 12)
        translate([x, y, T - face_t - 1]) linear_extrude(face_t + 2) rsq2d(5.0, 1.6, 0.5);
    }
    // Fugen der Ziegelmauer: Front und Seitenwaende
    translate([0, 0, T - joint_d]) linear_extrude(joint_d + J) front_joints2d();
    side_joints(Zs - J, T + J, -J, joint_ds);
    // Schriftzug ZOCKZIEGEL, vertieft, mittig auf der "Fensterbank" unter dem Display
    translate([W / 2 - pixel_text_w("ZOCKZIEGEL", logo_px) / 2, (front_plain[0] + 0.5) * course_h - 3.5 * logo_px, T - logo_depth])
      linear_extrude(logo_depth + 1) pixel_text2d("ZOCKZIEGEL", logo_px);
  }
}

// ================================================================ BACK ===
module back_shell() {
  usb_y = pbst_y1 - pbst_usb_y;
  difference() {
    union() {
      difference() {
        union() {
          intersection() { slab(0, 4 + J); chamfer_frustum(0, edge_c, false); }   // hinterer Teil mit Fase
          slab(4, Zs);
        }
        slab(floor_t, Zs + 1, wall);
      }
      // Schraubtuerme in den vier Ecken
      for (p = case_screws) linear_extrude(Zs - 0.1) corner2d(p, 3.5);
      // Rippen halten den Akku in seiner Wanne (0,5 mm Luft)
      for (y = [bat_y0 + 10, bat_y0 + bat_pocket[1] / 2, bat_y0 + bat_pocket[1] - 10])
        translate([bat_x0 + 5, y - 0.6, floor_t - J]) cube([bat_pocket[0] - 10, 1.2, z(lt_d0 + lt_t + bat_t + 0.7) - floor_t + J]);
      // Stuetzen hinter dem Pi (an seinen beiden oberen Befestigungsloechern)
      for (x = [pi_x0 + 3.5, pi_x0 + pi_w - 3.5]) at([x, pi_y0 + pi_h - 3.5])
        translate([0, 0, floor_t - J]) cylinder(d = 5, h = z(pi_d_bot + 0.3) - floor_t + J);
    }
    // Falz fuer die Zunge der Frontschale (schneidet auch die oberen Schraubtuerme frei)
    difference() { slab(Zs - lip_h, Zs + 1, lip_t); slab(Zs - lip_h - 1, Zs + 2, wall); }
    // Schrauben M2 x 10: Durchgang + tiefer Kopfsitz von hinten
    for (p = case_screws) at(p) {
      translate([0, 0, -1]) cylinder(d = m2_clear, h = Zs + 2);
      translate([0, 0, -1]) cylinder(d = 4.6, h = Zs - 6.0 + 1);
    }
    // microSD-Schlitz (rechte Wand) mit Fingerkerbe
    translate([W - wall - 1, sd_y - 6.5, z(sd_d) - 1.4]) cube([wall + 2, 13, 2.8]);
    translate([W + 5.2, sd_y, z(sd_d)]) rotate([90, 0, 0]) cylinder(r = 6, h = 9, center = true, $fn = 64);
    // Micro-USB-Ladebuchse (linke Wand), nach oben zur Trennfuge offen
    translate([-1, usb_y - 6, z(usb_d) - 4.0]) cube([wall + 2, 12, Zs - z(usb_d) + 5]);
    // Fugen der Ziegelmauer: Rueckseite und Seitenwaende
    translate([0, 0, -J]) linear_extrude(joint_d + J) back_joints2d();
    side_joints(-J, side_z_back, -J, joint_ds);
    // Lueftung hinter dem Pi: sechs Fugenstuecke sind durchgehend offen
    translate([0, 0, -1]) linear_extrude(floor_t + 2) vents2d();
    // Namensstein: Schriftzug von hinten lesbar (gespiegelt), vertieft
    translate([W / 2 + pixel_text_w("ZOCKZIEGEL", 1.0) / 2, (back_plain[0] + 0.5) * course_h - 3.5, -J])
      mirror([1, 0, 0]) linear_extrude(joint_d + J) pixel_text2d("ZOCKZIEGEL", 1.0);
    // Lichtloecher ueber den LEDs der Ladeplatine: Laden, Voll, Akku leer
    for (l = led_pos)
      translate([pbst_x0 + l[0], pbst_y1 - l[1], -1]) cylinder(d = 2.0, h = floor_t + 2);
  }
}

// ============================================================== TASTEN ===
// Alle Tasten: Kragen unten (liegt auf dem Taster auf), Kappe ragt durch die Front.
module action_button(asm = false) {
  h = face_t + btn_play + btn_out;
  translate(asm ? [0, 0, z(face_t + btn_play + flange_t)] : [0, 0, 0]) {
    linear_extrude(flange_t) btn_flange2d();
    hull() { linear_extrude(flange_t + h - 0.6) btn2d(); linear_extrude(flange_t + h) offset(delta = -0.6) btn2d(); }
  }
}
module pill_button(asm = false) {
  h = face_t + btn_play + pill_out;
  translate(asm ? [0, 0, z(face_t + btn_play + flange_t)] : [0, 0, 0]) {
    linear_extrude(flange_t) offset(r = flange) pill2d(pill_l, pill_w);
    hull() {
      linear_extrude(flange_t + h - 0.5) pill2d(pill_l, pill_w);
      linear_extrude(flange_t + h) offset(delta = -0.5) pill2d(pill_l, pill_w);
    }
  }
}
module menu_button(asm = false) {
  h = face_t + btn_play + menu_out;
  translate(asm ? [0, 0, z(face_t + btn_play + flange_t)] : [0, 0, 0]) {
    linear_extrude(flange_t) offset(r = flange) menu2d();
    hull() { linear_extrude(flange_t + h - 0.4) menu2d(); linear_extrude(flange_t + h) offset(delta = -0.4) menu2d(); }
  }
}
// Steuerkreuz: Scheibe liegt auf vier Tastern; als Kippgelenk dient eine von
// unten eingedrehte Schraube M2 x 6, deren Kopf auf der Platine aufsitzt.
module dpad(asm = false) {
  play = 0.5;                                   // mehr Luft als bei den Tasten: das Kreuz kippt
  h = face_t + play + dpad_out;
  translate(asm ? [0, 0, z(face_t + play + dpad_disc_t)] : [0, 0, 0]) difference() {
    union() {
      cylinder(d = dpad_disc, h = dpad_disc_t);
      linear_extrude(dpad_disc_t + h - 0.6) cross2d(dpad_span, dpad_arm);
      // Fase der Oberkante in drei Stufen (ein Kreuz ist nicht konvex, daher kein hull())
      for (i = [1 : 3]) translate([0, 0, dpad_disc_t + h - 0.6 + (i - 1) * 0.2 - J])
        linear_extrude(0.2 + J) offset(delta = -0.2 * i) cross2d(dpad_span, dpad_arm);
    }
    translate([0, 0, dpad_disc_t + h + 9.4]) sphere(r = 10, $fn = 96);   // Daumenmulde 0,6 mm
    translate([0, 0, -1]) cylinder(d = selftap_d, h = 4.4);              // Schraube M2 x 6 als Kippgelenk
  }
}

// ====================================================== UNTERER TRAEGER ===
// Platte hinter der Tastenplatine: traegt den Akku (Wanne) und den Pico.
module lower_tray() {
  zf = z(lt_d0);            // Vorderseite der Platte
  zb = z(lt_d0 + lt_t);     // Rueckseite der Platte
  difference() {
    union() {
      // Platte: breite Zone mit Akkuwanne, schmalere Zone fuer den Pico
      translate([0, 0, zb]) linear_extrude(lt_t) intersection() { outline(wall + 0.4); union() {
        translate([bat_x0 - 1.2, bat_y0 - 1.2]) square([bat_pocket[0] + 2.4, bat_pocket[1] + 2.4]);
        hull() { translate([13, 5.4]) circle(r = 2); translate([W - 13, 5.4]) circle(r = 2); translate([11, bat_y0 - 1.2]) square([W - 22, 0.1]); }
        for (p = tray_side_boss) hull() { at(p) circle(d = 6.2); translate([p[0] < W / 2 ? 10 : W - 14, p[1] - 3.1]) square([4, 6.2]); }
      } }
      // Akkuwanne: Waende nach hinten
      translate([0, 0, zb - bat_wall_h]) linear_extrude(bat_wall_h + J) difference() {
        translate([bat_x0 - 1.2, bat_y0 - 1.2]) square([bat_pocket[0] + 2.4, bat_pocket[1] + 2.4]);
        translate([bat_x0, bat_y0]) square(bat_pocket);
        // Kabelaustritte links und rechts oben, Fingeraussparungen unten
        translate([bat_x0 - 2, bat_y0 + bat_pocket[1] - 12]) square([bat_pocket[0] + 4, 8]);
        translate([W / 2 - 9, bat_y0 - 2]) square([18, 4]);
      }
      // Pico: zwei Schraubpfosten (diagonal) und zwei Auflagen
      // (die beiden Pfosten am USB-Ende sind zur Buchse hin abgeflacht: die 8 mm breite
      //  Micro-USB-Buchse beginnt 1,7 mm neben der Lochmitte – Pico-Datenblatt, Abb. 3)
      if (board_variant == "lochraster")
      for (i = [0 : 3]) translate([pico_x0 + pico_holes[i][0], pico_y0 + pico_holes[i][1], zb - pico_stand])
        linear_extrude(pico_stand + J) difference() {
          circle(d = 3.6);
          if (i < 2) translate([-3, pico_holes[i][1] < pico[1] / 2 ? 1.45 : -1.45 - 3]) square([6, 3]);
        }
    }
    // Senkschrauben M2 x 14 durch Distanzhuelse und Tastenplatine
    for (p = pb_holes) at(p) {
      translate([0, 0, zb - 1]) cylinder(d = m2_clear, h = lt_t + 2);
      translate([0, 0, zb - 0.01]) cylinder(d1 = 4.4, d2 = m2_clear, h = 1.25);
    }
    for (p = tray_side_boss) at(p) translate([0, 0, zb - 1]) cylinder(d = m2_clear, h = lt_t + 2);
    if (board_variant == "lochraster")
    for (i = [0, 3]) translate([pico_x0 + pico_holes[i][0], pico_y0 + pico_holes[i][1], zb - pico_stand - 1])
      cylinder(d = selftap_d, h = pico_stand + lt_t + 2);
  }
}
// Druckstueck zwischen Lautsprechermagnet und unterem Traeger: haelt den
// Lautsprecher in seinem Ring (mit duennem Schaumklebeband aufsetzen).
spk_pad_h = lt_d0 - face_t - spk_h - 0.8;
module speaker_pad() { cylinder(d = 12, h = spk_pad_h); }
module spacer() {
  len = lt_d0 - pb_d - pb_t;        // 5,9 mm zwischen Tastenplatine und Traeger
  difference() { cylinder(d = 5.6, h = len); translate([0, 0, -1]) cylinder(d = m2_clear, h = len + 2); }
}

// ======================================================= OBERER TRAEGER ===
// Platte hinter dem Display: mit 2 x M2,5 an den Muttern des Displays und mit
// 2 x M2 an der Frontschale verschraubt (haelt das Display), traegt Ladeplatine
// und Verstaerker.
module upper_tray() {
  zf = z(ut_d0); zb = z(ut_d0 + ut_t);
  y0 = pi_y0 + pi_h + 0.8;
  difference() {
    union() {
      translate([0, 0, zb]) linear_extrude(ut_t) difference() {
        union() {
          translate([wall + 0.5, y0]) square([W - 2 * wall - 1.0, dp_y1 - 0.3 - y0]);
          for (p = ut_boss) translate([p[0] - 3.5, dp_y1 - 1]) square([7, H - wall - 0.3 - dp_y1 + 1]);
        }
        // Freiraum fuer Akkustecker und Kabelkanal (links unten)
        translate([0, y0 - 1]) square([pbst_x0 + pbst_jst_x + 6, pbst_y1 - pbst[1] - 1.5 - y0 + 1]);
      }
      // Ladeplatine: zwei Schraubpfosten + Auflage am anderen Ende
      for (h = pbst_holes) translate([pbst_x0 + h[0], pbst_y1 - h[1], zb - pbst_stand]) cylinder(d = 5, h = pbst_stand + J);
      translate([pbst_x0 + pbst[0] - 4, pbst_y1 - pbst[1] + 2, zb - pbst_stand]) cube([3, pbst[1] - 4, pbst_stand + J]);
      // Verstaerker: zwei Schraubpfosten + Auflage (nur beim Lochraster-Aufbau; sonst sitzt er auf der Hauptplatine)
      if (board_variant == "lochraster") {
        for (h = pam_holes) translate([pam_x0 + h[0], pam_y1 - h[1], zb - pam_stand]) cylinder(d = 4.6, h = pam_stand + J);
        translate([pam_x0 + 6, pam_y1 - pam[1] + 1, zb - pam_stand]) cube([2.5, pam[1] - 2, pam_stand + J]);
      }
    }
    for (x = dp_nut_x) translate([dp_x0 + x, nut_y, zb - 1]) cylinder(d = m25_clear, h = ut_t + 2);
    for (p = ut_boss) at(p) translate([0, 0, zb - 1]) cylinder(d = m2_clear, h = ut_t + 2);
    for (h = pbst_holes) translate([pbst_x0 + h[0], pbst_y1 - h[1], zb - pbst_stand - 1]) cylinder(d = selftap_d, h = pbst_stand + ut_t + 2);
    if (board_variant == "lochraster")
    for (h = pam_holes) translate([pam_x0 + h[0], pam_y1 - h[1], zb - pam_stand - 1]) cylinder(d = selftap_d, h = pam_stand + ut_t + 2);
  }
}

// ========================================================== TESTSTUECKE ===
// 1) Tastenprobe: Ausschnitt der Frontwand mit einer Aktionstaste, einer
//    Pillentaste und zwei Domen in Originalhoehe. Ein Reststueck Lochraster mit
//    einem Taster zeigt, ob Tastenhub und Spiel stimmen.
module test_button() {
  bx = 34; by = 30;
  difference() {
    union() {
      cube([bx, by, face_t]);
      for (p = [[3 * P - 3 * P + 5, 15 + 1.5 * P], [5 + 6 * P, 15 - 1.5 * P]])
        translate([p[0], p[1], 0]) difference() {
          cylinder(d = 6.4, h = pb_d);
          translate([0, 0, pb_d - insert_len - 1.2]) cylinder(d = insert_d, h = insert_len + 2);
        }
    }
    translate([5 + 3 * P, 15, -1]) linear_extrude(face_t + 2) offset(r = tol) btn2d();
    translate([5 + 3 * P + 13.5, 24.5, -1]) linear_extrude(face_t + 2) offset(r = tol) pill2d(pill_l, pill_w);
    // ein Stueck Fuge zum Ausprobieren (Breite, Tiefe, Ausmalen)
    translate([-1, 6, -J]) cube([bx + 2, joint_w, joint_d + J]);
    translate([27, -1, -J]) cube([joint_w, 7.8, joint_d + J]);
  }
}
// 2) Passprobe: Einsatzbohrungen, Kernloch, Schlitze fuer USB, microSD, Schalter
module test_fit() {
  difference() {
    cube([40, 22, 7]);
    translate([6, 6, 7 - insert_len - 1.2]) cylinder(d = insert_d, h = 10);
    translate([14, 6, 7 - insert_len - 1.2]) cylinder(d = insert_d + 0.2, h = 10);
    translate([22, 6, 1]) cylinder(d = selftap_d, h = 10);
    translate([29, 6, 1]) cylinder(d = selftap_d + 0.2, h = 10);
    translate([36, 6, -1]) cylinder(d = m2_clear, h = 10);
    translate([4, 14, -1]) cube([12, 8 + 1, 2.4 + 1]);            // Micro-USB-Oeffnung (liegend)
    translate([20, 12.5, 2]) cube([13, 2.8, 10]);                 // microSD-Schlitz
    translate([20, 17, -1]) cube([4.8, 2.2, 10]);                 // Schlitz Schiebeschalter
    translate([28, 17, -1]) linear_extrude(10) offset(r = tol) menu2d();
  }
}
// 3) Falzprobe: je 30 mm Zunge (Front) und Falz (Rueck) zum Zusammenstecken
module test_lip() {
  // Rueckschalen-Stueck: steht mit der Wand auf dem Bett, Falz oben
  translate([-20, 0, -(Zs - 8)]) intersection() { translate([20, -1, Zs - 9]) cube([30, 9, 12]); back_shell_plain(); }
  // Frontschalen-Stueck: umgedreht, Zunge zeigt nach oben
  translate([-20, 22, Zs + 6]) rotate([180, 0, 0]) intersection() { translate([20, -1, Zs - 6]) cube([30, 9, 14]); front_shell_plain(); }
}
module front_shell_plain() {
  difference() { slab(Zs, Zs + 6); slab(Zs - 1, Zs + 7, wall); }
  difference() { slab(Zs - lip_h + lip_gap, Zs, wall - lip_t); slab(Zs - lip_h - 1, Zs + 1, wall); }
}
module back_shell_plain() {
  difference() {
    slab(Zs - 8, Zs);
    slab(Zs - 9, Zs + 1, wall);
    difference() { slab(Zs - lip_h, Zs + 1, lip_t); slab(Zs - lip_h - 1, Zs + 2, wall); }
  }
}

// ==================================================== BAUTEIL-ATTRAPPEN ===
// Vereinfachte Huellkoerper der gekauften Bauteile – nur fuer Montageansicht
// und Kollisionspruefung, NICHT drucken.
module box(p0, p1) { translate(p0) cube([p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]]); }
module mock_display() {
  box([dp_x0, dp_y0, z(dp_d_back)], [dp_x0 + dp_pcb_w, dp_y1, z(dp_d_back - dp_pcb_t)]);                 // Platine
  box([gl_x0, gl_y0, z(dp_d_back - dp_pcb_t)], [gl_x0 + dp_glass_w, gl_y1, z(face_t)]);                  // LCD + Glas
  box([dp_x0 + 2, dp_y0 + 8, z(dp_d_back + dp_back_parts)], [dp_x0 + dp_pcb_w - 2, dp_y1 - 2, z(dp_d_back)]); // Bauteile hinten
  box([hdr_cx - dp_hdr_w / 2, hdr_cy - dp_hdr_d / 2, z(dp_d_back + dp_hdr_h)], [hdr_cx + dp_hdr_w / 2, hdr_cy + dp_hdr_d / 2, z(dp_d_back)]);
  for (x = dp_nut_x) translate([dp_x0 + x, nut_y, z(dp_d_back + dp_nut_h)]) cylinder(d = dp_nut_d, h = dp_nut_h);
}
module mock_pi() {
  zt = z(pi_d_top);
  box([pi_x0, pi_y0, z(pi_d_bot)], [pi_x0 + pi_w, pi_y0 + pi_h, zt]);                                     // Platine
  box([hdr_cx - 25.4, hdr_cy - 2.5, zt], [hdr_cx + 25.4, hdr_cy + 2.5, zt + pi_hdr_base]);                // Sockel Stiftleiste
  box([hdr_cx - 25.4, hdr_cy - 2.5, z(pi_d_bot + 2.0)], [hdr_cx + 25.4, hdr_cy + 2.5, z(pi_d_bot)]);      // Loetstellen + Litzen
  yp = pi_y0 + pi_h;                                                                                      // Kante mit den Buchsen
  box([pi_x0 + pi_w - 12.4 - 5.6, yp - 7.5, zt], [pi_x0 + pi_w - 12.4 + 5.6, yp + 0.6, zt + 3.2]);        // Mini-HDMI
  for (c = [41.4, 54]) box([pi_x0 + pi_w - c - 4, yp - 5.6, zt], [pi_x0 + pi_w - c + 4, yp + 1.2, zt + 2.7]); // Micro-USB
  box([pi_x0 + pi_w - 14.5, sd_y - 6, zt], [pi_x0 + pi_w, sd_y + 6, zt + 1.8]);                           // Kartenhalter
  box([pi_x0 + pi_w - 13, sd_y - 5.5, z(sd_d) - 0.5], [pi_x0 + pi_w + pi_sd_over, sd_y + 5.5, z(sd_d) + 0.5]); // microSD-Karte
  box([pi_x0 + 22, pi_y0 + 9, zt], [pi_x0 + 38, pi_y0 + 25, zt + 1.5]);                                   // Prozessor
}
module tact(p, rot = 0) {
  translate([p[0], p[1], z(pb_d)]) rotate(rot) { translate([-3, -3, 0]) cube([6, 6, 3.4]); cylinder(d = 3.5, h = sw_h); }
}
// Umriss der Hauptplatine: Hauptfeld (wie die Lochrasterplatine) + Lappen nach unten
module mainboard2d() {
  offset(r = mb_r) offset(delta = -mb_r) union() {
    translate([pb_x0, pb_y0]) square([pb_w, pb_h]);
    translate([mb_tab_x0, mb_tab_y0]) square([mb_tab_x1 - mb_tab_x0, pb_y0 - mb_tab_y0 + 1]);
  }
}
module mock_board() {
  if (board_variant == "pcb") {
    translate([0, 0, z(pb_d + pb_t)]) linear_extrude(pb_t) mainboard2d();
    box([mb_j1_x - 1.2, mb_j1_y0 - 8 * P - 1.2, z(pb_d + pb_t + 2.5)], [mb_j1_x + 1.2, mb_j1_y0 + 1.2, z(pb_d + pb_t)]);   // Loetaugen der Litzen
  } else {
    box([pb_x0, pb_y0, z(pb_d + pb_t)], [pb_x0 + pb_w, pb_y1, z(pb_d)]);
  }
  box([pb_x0 + 9.5, pb_y0 + 2, z(pb_d + pb_t + 2.5)], [pb_x0 + pb_w - 9.5, pb_y1 - 2, z(pb_d + pb_t)]);   // Loetseite + Litzen (ohne Schraubecken)
  for (s = dpad_sw) tact([dpad_c[0] + s[0], dpad_c[1] + s[1]], s[2]);
  for (s = abxy_sw) tact([abxy_c[0] + s[0], abxy_c[1] + s[1]], s[2]);
  for (p = [sel_c, menu_c, sta_c]) tact(p);
  translate([slide_c[0] - 4.25, slide_c[1] - 1.75, z(pb_d)]) cube([8.5, 3.5, 4.7]);                        // Schiebeschalter (1,2 mm hoch eingeloetet)
  translate([slide_c[0] - 0.75, slide_c[1] - 0.75, z(pb_d)]) cube([1.5, 1.5, 8.5]);
  at(dpad_c) translate([0, 0, z(pb_d)]) cylinder(d = 3.8, h = 1.6);                                        // Kopf der Kippschraube
}
module mock_pico() {
  if (board_variant == "pcb") {
    // flach auf der Rueckseite des Lappens: Platine 1,0 mm, darauf Bauteile (USB-Buchse 2,8 mm hoch)
    zt = z(pb_d + pb_t);
    y0 = mb_pico_yc - pico[1] / 2;
    box([mb_pico_x0, y0, zt - 1.0], [mb_pico_x0 + pico[0], y0 + pico[1], zt]);
    box([mb_pico_x0 - 1.3, mb_pico_yc - 4, zt - 1.0 - 2.8], [mb_pico_x0 + 4.5, mb_pico_yc + 4, zt - 1.0]);    // Micro-USB
    box([mb_pico_x0 + 6, y0 + 2.5, zt - 1.0 - 2.0], [mb_pico_x0 + pico[0] - 2, y0 + pico[1] - 2.5, zt - 1.0]);   // Bauteile, Taster BOOTSEL
  } else {
    zp = z(lt_d0 + lt_t + pico_stand);
    box([pico_x0, pico_y0, zp - 1.0], [pico_x0 + pico[0], pico_y0 + pico[1], zp]);
    box([pico_x0 - 1.3, pico_y0 + 6.5, zp], [pico_x0 + 4.5, pico_y0 + 14.5, zp + 2.8]);                      // Micro-USB (zeigt zur Platte)
    box([pico_x0 + 2, pico_y0 + 1, zp - 3.0], [pico_x0 + pico[0] - 2, pico_y0 + pico[1] - 1, zp - 1.0]);     // Litzen
  }
}
module mock_powerboost() {
  zp = z(ut_d0 + ut_t + pbst_stand);
  box([pbst_x0, pbst_y1 - pbst[1], zp - 1.6], [pbst_x0 + pbst[0], pbst_y1, zp]);
  box([pbst_x0 + 1.5, pbst_y1 - pbst[1] + 0.5, zp - 1.6 - 6.0], [pbst_x0 + pbst[0] - 1, pbst_y1 - 3, zp - 1.6]); // Bauteile inkl. JST
  box([pbst_x0 - 0.4, pbst_y1 - pbst_usb_y - 4, zp - 1.6 - 2.7], [pbst_x0 + 5.6, pbst_y1 - pbst_usb_y + 4, zp - 1.6]); // Micro-USB
}
module mock_pam() {
  if (board_variant == "pcb") {
    // hochkant auf der Vorderseite des Lappens, auf einer 5-poligen Stiftleiste (Sockel als Abstandhalter)
    zf = z(pb_d);
    hy = mb_pam_y1 - 3.048;                                                                             // Stiftreihe (Eagle-Datei)
    box([mb_pam_x0, mb_pam_y1 - pam[0], zf + mb_pam_gap], [mb_pam_x0 + pam[1], mb_pam_y1, zf + mb_pam_gap + mb_pam_h]);
    box([mb_pam_x0 + 1.27, hy - 1.27, zf], [mb_pam_x0 + 13.97, hy + 1.27, zf + mb_pam_gap]);            // Sockel der Stiftleiste
    box([mb_pam_x0 + 1.9, hy - 0.6, zf + mb_pam_gap + mb_pam_h], [mb_pam_x0 + 13.3, hy + 0.6, zf + mb_pam_gap + mb_pam_h + 0.6]);   // gekuerzte Stifte + Lot
    box([mb_pam_x0 + 1.9, hy - 0.9, z(pb_d + pb_t + 1.6)], [mb_pam_x0 + 13.3, hy + 0.9, z(pb_d + pb_t)]);   // Loetstellen auf der Rueckseite
  } else {
    zp = z(ut_d0 + ut_t + pam_stand);
    box([pam_x0, pam_y1 - pam[1], zp - 1.6], [pam_x0 + pam[0], pam_y1, zp]);
    box([pam_x0 + 1, pam_y1 - pam[1] + 1, zp - 1.6 - 3.5], [pam_x0 + pam[0] - 1, pam_y1 - 1, zp - 1.6]);
  }
}
module mock_battery() {
  box([W / 2 - bat_l / 2, bat_y0 + 0.75, z(lt_d0 + lt_t + 0.2 + bat_t)], [W / 2 + bat_l / 2, bat_y0 + 0.75 + bat_w, z(lt_d0 + lt_t + 0.2)]);
}
module mock_speaker() { at([spk_x, spk_y]) translate([0, 0, z(face_t + spk_h)]) cylinder(d = spk_d, h = spk_h); }
module mock_plugs() {
  // Micro-USB-Ladestecker (11 x 7 mm Griffstueck) und Akkustecker JST-PH
  zc = z(usb_d);
  box([-18, pbst_y1 - pbst_usb_y - 5.5, zc - 3.5], [pbst_x0 - 0.5, pbst_y1 - pbst_usb_y + 5.5, zc + 3.5]);
  zp = z(ut_d0 + ut_t + pbst_stand) - 1.6;
  box([pbst_x0 + pbst_jst_x - 3, pbst_y1 - pbst[1] - 8, zp - 5.5], [pbst_x0 + pbst_jst_x + 3, pbst_y1 - pbst[1], zp - 0.5]);
}

// ============================================================== AUSGABE ===
module buttons_asm() {
  at(dpad_c) dpad(true);
  for (s = abxy_sw) at([abxy_c[0] + s[0], abxy_c[1] + s[1]]) action_button(true);
  for (p = [sel_c, sta_c]) at(p) pill_button(true);
  at(menu_c) menu_button(true);
}
module spacers_asm() { for (p = pb_holes) at(p) translate([0, 0, z(lt_d0)]) spacer(); }
module speaker_pad_asm() { at([spk_x, spk_y]) translate([0, 0, z(lt_d0)]) speaker_pad(); }
module mocks() {
  color("#1c1c1c") mock_display();
  color("#2e7d32") mock_pi();
  color("#b58900") mock_board();
  color("#1b5e20") mock_pico();
  color("#1565c0") mock_powerboost();
  color("#1565c0") mock_pam();
  color("#9e9e9e") mock_battery();
  color("#424242") mock_speaker();
}
module flip(zref) { translate([0, H, zref]) rotate([180, 0, 0]) children(); }   // Vorderseite nach unten aufs Druckbett

if (part == "assembly") {
  color(col_front, 0.35) front_shell();
  color(col_back, 0.35) back_shell();
  color(col_joints) { paint_front(); paint_back(); }
  color(col_buttons) buttons_asm();
  color(col_trays) { lower_tray(); upper_tray(); spacers_asm(); if (board_variant == "lochraster") speaker_pad_asm(); }
  mocks();
} else if (part == "exploded") {
  translate([0, 0, 60]) { color(col_front) front_shell(); color(col_joints) paint_front(); }
  translate([0, 0, 85]) color(col_buttons) buttons_asm();
  translate([0, 0, 30]) { color("#1c1c1c") mock_display(); color("#b58900") mock_board(); color("#424242") mock_speaker(); }
  translate([0, 0, 5]) color(col_trays) { upper_tray(); spacers_asm(); }
  translate([0, 0, -10]) { color("#2e7d32") mock_pi(); color("#1565c0") { mock_powerboost(); mock_pam(); } }
  translate([0, 0, -25]) color(col_trays) lower_tray();
  translate([0, 0, -45]) { color("#9e9e9e") mock_battery(); color("#1b5e20") mock_pico(); }
  translate([0, 0, -80]) { color(col_back) back_shell(); color(col_joints) paint_back(); }
}
else if (part == "paint_front")   paint_front();
else if (part == "paint_back")    paint_back();
else if (part == "front")         { if (mode == "print") flip(T) front_shell(); else front_shell(); }
else if (part == "back")          back_shell();
else if (part == "dpad")          { if (mode == "print") dpad(); else at(dpad_c) dpad(true); }
else if (part == "action_button") { if (mode == "print") action_button(); else for (s = abxy_sw) at([abxy_c[0] + s[0], abxy_c[1] + s[1]]) action_button(true); }
else if (part == "pill_button")   { if (mode == "print") pill_button(); else for (p = [sel_c, sta_c]) at(p) pill_button(true); }
else if (part == "menu_button")   { if (mode == "print") menu_button(); else at(menu_c) menu_button(true); }
else if (part == "lower_tray")    { if (mode == "print") flip(z(lt_d0)) lower_tray(); else lower_tray(); }
else if (part == "upper_tray")    { if (mode == "print") flip(z(ut_d0)) upper_tray(); else upper_tray(); }
else if (part == "spacer")        { if (mode == "print") spacer(); else spacers_asm(); }
else if (part == "speaker_pad")   { if (mode == "print") speaker_pad(); else speaker_pad_asm(); }
else if (part == "test_button")   test_button();
else if (part == "test_fit")      test_fit();
else if (part == "test_lip")      test_lip();
else if (part == "mock_display")    mock_display();
else if (part == "mock_pi")         mock_pi();
else if (part == "mock_board")      mock_board();
else if (part == "mock_pico")       mock_pico();
else if (part == "mock_powerboost") mock_powerboost();
else if (part == "mock_pam")        mock_pam();
else if (part == "mock_battery")    mock_battery();
else if (part == "mock_speaker")    mock_speaker();
else if (part == "mock_plugs")      mock_plugs();
