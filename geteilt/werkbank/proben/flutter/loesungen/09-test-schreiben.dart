import 'dart:io';

import '../lib/zaehler.dart';

void main() {
  var fehler = 0;
  void pruefe(List<bool?> staende, ({int offen, int erledigt}) soll) {
    final ist = zaehle(staende);
    if (ist != soll) {
      stderr.writeln('FEHLER: zaehle($staende) ist $ist, erwartet $soll');
      fehler++;
    }
  }

  pruefe([], (offen: 0, erledigt: 0));
  pruefe([null], (offen: 0, erledigt: 0));
  pruefe([false], (offen: 1, erledigt: 0));
  pruefe([true, true], (offen: 0, erledigt: 2));
  pruefe([true, false, null, false, true, false], (offen: 3, erledigt: 2));
  exitCode = fehler == 0 ? 0 : 1;
}
