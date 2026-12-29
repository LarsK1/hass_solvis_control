# Reading registers

| Adresse   | Solvis Beschreibung                            | Unterstützt seit V | Sensortyp | Conf.-Option | Bemerkung                 | Min | Max    | Einheit                  |
| --------- | ---------------------------------------------- | ------------------ | --------- | ------------ | ------------------------- | --- | ------ | ------------------------ |
| 0         | Setup 1                                        |                    |           |              |                           |     |        |                          |
| 1         | Setup 2                                        |                    |           |              |                           |     |        |                          |
| 2         | Anzahl Heizkreise                              | 2.0.0              | 0         | 0            | #173                      | 1   | 3      |                          |
| 2049      | Zirkulation Betriebsart                        | 0.9                | 0         | 0            |                           | 0   | 3      |                          |
| 3840      | Analog Out 1 Status                            | 1.1.0              | 0         | 0            |                           | 0   | 3      |                          |
| 3845      | Analog Out 2 Status                            | 1.1.0              | 0         | 0            |                           | 0   | 3      |                          |
| 3850      | Analog Out 3 Status                            | 1.1.0              | 0         | 0            |                           | 0   | 3      |                          |
| 3855      | Analog Out 4 Status                            | 1.1.0              | 0         | 0            |                           | 0   | 3      |                          |
| 3860      | Analog Out 5 Status                            | 1.1.0              | 0         | 0            |                           | 0   | 3      |                          |
| 3865      | Analog Out 6 Status                            | 1.1.0              | 0         | 0            |                           | 0   | 3      |                          |
| 32768     | Unix Timestamp high                            |                    |           |              |                           |     |        |                          |
| 32769     | Unix Timestamp low                             |                    |           |              |                           |     |        |                          |
| 32770     | Version SC3                                    | 0.9                | 0         | 0            |                           |     |        |                          |
| 32771     | Version NBG                                    | 0.9                | 0         | 0            |                           |     |        |                          |
| 33024     | Temp S1                                        | 0.1                | 0         | 0            |                           |     | 0,1 °C |                          |
| 33025     | Temp S2                                        | 0.1                | 0         | 0            |                           |     | 0,1 °C |                          |
| 33026     | Temp S3                                        | 0.1                | 0         | 0            |                           |     | 0,1 °C |                          |
| 33027     | Temp S4                                        | 0.1                | 0         | 0            |                           |     | 0,1 °C |                          |
| 33028     | Temp S5                                        | 0.9                | 0         | 3            |                           |     | 0,1 °C |                          |
| 33029     | Temp S6                                        | 0.9                | 0         | 3            |                           |     | 0,1 °C |                          |
| 33030     | Temp S7                                        | 0.9                | 0         | 3            |                           |     | 0,1 °C |                          |
| 33031     | Temp S8                                        | 0.1                | 0         | 3            |                           |     | 0,1 °C |                          |
| 33032     | Temp S9                                        | 0.1                | 0         | 0            |                           |     | 0,1 °C |                          |
| 33033     | Temp S10                                       | 0.1                | 0         | 0            |                           |     | 0,1 °C |                          |
| 33034     | Temp S11                                       | 0.1                | 0         | 0            |                           |     | 0,1 °C |                          |
| 33035     | Temp S12                                       | 1.0.0              | 0         | 0            |                           |     | 0,1 °C |                          |
| 33036     | Temp S13                                       | 1.0.0              | 0         | 1            |                           |     | 0,1 °C |                          |
| 33037     | Temp S14                                       |                    |           |              |                           |     | 0,1 °C |                          |
| 33038     | Temp S15                                       | 0.1                | 0         | 0            |                           |     | 0,1 °C |                          |
| 33039     | Temp S16                                       | 1.0                | 0         | 2            |                           |     | 0,1 °C |                          |
| 33040     | Volumenstrom S17                               | 0.9                | 0         | 3            |                           |     |        | L/h (SC3); L/min (SC2)   |
| 33041     | Volumenstrom S18                               | 0.1                | 0         | 0            |                           |     |        | L/min                    |
| 33042     | Analog In 1                                    |                    |           |              |                           |     |        | 0,1 V                    |
| 33043     | Analog In 2                                    |                    |           |              |                           |     |        | 0,1 V                    |
| 33044     | Analog In 3                                    |                    |           |              |                           |     |        | 0,1 V                    |
| 33045     | DigIn Störungen                                | 1.1.1              | 0         | 0            |                           |     |        |                          |
| 33280     | Ausgang A1                                     | 0.1                | 4         | 0            |                           | 0   | 100    | 100                      |
| 33281     | Ausgang A2                                     | 0.1                | 4         | 4            | #53                       | 0   | 200    | 200                      |
| 33282     | Ausgang A3                                     | 1.0                | 4         | 0            |                           | 0   | 100    | 100                      |
| 33283     | Ausgang A4                                     | 1.0                | 4         | 1            |                           | 0   | 100    | 100                      |
| 33284     | Ausgang A5                                     | 1.0                | 4         | 2            |                           | 0   | 100    | 100                      |
| 33285     | Ausgang A6                                     | 2.0.0              | 4         | 2            | #138                      | 0   | 100    | 100                      |
| 33286     | Ausgang A7                                     | 2.0.0              | 4         | 2            | #138                      | 0   | 100    | 100                      |
| 33287     | Ausgang A8                                     | 2.0.0              | 4         | 0            |                           | 0   | 100    | 100                      |
| 33288     | Ausgang A9                                     | 2.0.0              | 4         | 0            |                           | 0   | 100    | 100                      |
| 33289     | Ausgang A10                                    | 2.0.0              | 4         | 1            | #138                      | 0   | 100    | 100                      |
| 33290     | Ausgang A11                                    | 2.0.0              | 4         | 1            | #138                      | 0   | 100    | 100                      |
| 33291     | Ausgang A12                                    | 0.1                | 4         | 0            | #138, #283                | 0   | 100    | 100                      |
| 33292     | Ausgang A13                                    | 2.0.0              | 4         | 4            | #138, #283                | 0   | 100    | 100                      |
| 33293     | Ausgang A14                                    | 2.0.0              | 4         | 4            |                           | 0   | 100    | 100                      |
| 33294     | Analog Out O1                                  | 2.0.0              | 0         | 0            |                           | 0   | 100    | % (PWM) / 0,1 V (0-10 V) |
| 33295     | Analog Out O2                                  | 2.0.0              | 0         | 3            |                           | 0   | 100    | % (PWM) / 0,1 V (0-10 V) |
| 33296     | Analog Out O3                                  | 2.0.0              | 0         | 3            |                           | 0   | 100    | % (PWM) / 0,1 V (0-10 V) |
| 33297     | Analog Out O4                                  | 2.0.0              | 0         | 4            |                           | 0   | 100    | % (PWM) / 0,1 V (0-10 V) |
| 33298     | Analog Out O5                                  | 2.0.0              | 0         | 0            |                           | 0   | 100    | % (PWM) / 0,1 V (0-10 V) |
| 33299     | Analog Out O6                                  | 2.0.0              | 0         | 0            |                           | 0   | 100    | % (PWM) / 0,1 V (0-10 V) |
| ~~33536~~ | ~~Laufzeit Brennerstufe 1~~                    | ~~1.1.1~~          | ~~0~~     | ~~0~~        | #116                      |     |        |                          |
| 33536     | Solarthermie Wärmemenge                        | 2.0.0              | 0         | 3            | #116, #173                |     |        | 10 kWh                   |
| ~~33537~~ | ~~Brennerstarts Stufe 1~~                      | ~~0.1~~            | ~~0~~     | ~~0~~        | #115                      |     |        |                          |
| 33537     | Wärmemenge Wärmeerzeuger 1 / Wärmepumpe        | 2.0.0              | 0         | 0 (4)        | #115, #173                |     |        | 10 kWh                   |
| ~~33538~~ | ~~Laufzeit Brennerstufe 2~~                    | ~~1.1.1~~          | ~~0~~     | ~~0~~        | #116                      |     |        |                          |
| 33538     | Wärmemenge Wärmeerzeuger 2 / Brenner           | 2.0.0              | 0         | 0            | #116, #173                |     |        | 10 kWh                   |
| ~~33539~~ | ~~Wärmeerzeuger SX aktuelle Leistung~~         | ~~0.1~~            | ~~0~~     | ~~0~~        | #54                   |     |        | ~~W~~                    |
| 33539     | Wärmemenge PV2Heat                             | 2.0.0              | 0         | 0            | #54, #173             |     | 10 kWh |                          |
| ~~33540~~ | ~~Ionisationsstrom~~                           | ~~0.9~~            | ~~0~~     | ~~0~~        | #173                      |     |        | ~~mA~~                   |
| 33540     | Wärmemenge Warmwasser                          | 2.0.0              | 0         | 0            | #173                      |     |        | 10 kWh                   |
| 33541     | Wärmemenge Heizkreise                          | 2.0.0              | 0         | 0            | #173, SC3 only (#264) |     |        | 10 kWh                   |
| 33546     | aktuelle Leistung Wärmeerzeuger 2 (thermisch)  | 2.0.0              | 0         | 0            | #173, SC3 only (#264) |     |        | 0,1 kW                   |
| 33547     | aktuelle Leistung Wärmeerzeuger 2 (elektrisch) | 2.0.0              | 0         | 0            | #173, SC3 only (#264) |     |        | 0,1 kW                   |
| 33548     | PV2Heat Leistung elektrisch                    | 2.0.0              | 0         | 0            | #55, #173                 |     |        | 0,1 kW                   |
| 33549     | aktuelle Leistung Warmwasser (thermisch)       | 2.0.0              | 0         | 0            | #173, SC3 only (#264) |     |        | 0,1 kW                   |
| 33550     | Wärmemengenzähler Leistung                     | 2.0.0              | 0         | 5            | #121                      |     |        | 0,1 kW                   |
| 33552     | Laufzeit Solarpumpe 1                          | 2.0.0              | 0         | 3            | #173, SC3 only (#264) |     |        | h                        |
| 33553     | Laufzeit Solarpumpe 2                          | 2.0.0              | 0         | 3            | #173, SC3 only (#264) |     |        | h                        |
| 33792     | Meldungen Anzahl                               | 2.0.0              | 0         | 0            | #173                      |     |        |                          |
| 33793     | Meldung 1 Code                                 |                    |           |              |                           |     |        |                          |
| 33796     | Meldung 1 Par 1                                |                    |           |              |                           |     |        |                          |
| 33797     | Meldung 1 Par 2                                |                    |           |              |                           |     |        |                          |
| 33794     | Meldung 1 UnixZeit H                           |                    |           |              |                           |     |        |                          |
| 33795     | Meldung 1 UnixZeit L                           |                    |           |              |                           |     |        |                          |
| 33838     | Meldung 10 Code                                |                    |           |              |                           |     |        |                          |
| 33841     | Meldung 10 Par 1                               |                    |           |              |                           |     |        |                          |
| 33842     | Meldung 10 Par 2                               |                    |           |              |                           |     |        |                          |
| 33839     | Meldung 10 UnixZeit H                          |                    |           |              |                           |     |        |                          |
| 33840     | Meldung 10 UnixZeit L                          |                    |           |              |                           |     |        |                          |
| 33798     | Meldung 2 Code                                 |                    |           |              |                           |     |        |                          |
| 33801     | Meldung 2 Par 1                                |                    |           |              |                           |     |        |                          |
| 33802     | Meldung 2 Par 2                                |                    |           |              |                           |     |        |                          |
| 33799     | Meldung 2 UnixZeit H                           |                    |           |              |                           |     |        |                          |
| 33800     | Meldung 2 UnixZeit L                           |                    |           |              |                           |     |        |                          |
| 33803     | Meldung 3 Code                                 |                    |           |              |                           |     |        |                          |
| 33806     | Meldung 3 Par 1                                |                    |           |              |                           |     |        |                          |
| 33807     | Meldung 3 Par 2                                |                    |           |              |                           |     |        |                          |
| 33804     | Meldung 3 UnixZeit H                           |                    |           |              |                           |     |        |                          |
| 33805     | Meldung 3 UnixZeit L                           |                    |           |              |                           |     |        |                          |
| 33808     | Meldung 4 Code                                 |                    |           |              |                           |     |        |                          |
| 33811     | Meldung 4 Par 1                                |                    |           |              |                           |     |        |                          |
| 33812     | Meldung 4 Par 2                                |                    |           |              |                           |     |        |                          |
| 33809     | Meldung 4 UnixZeit H                           |                    |           |              |                           |     |        |                          |
| 33810     | Meldung 4 UnixZeit L                           |                    |           |              |                           |     |        |                          |
| 33813     | Meldung 5 Code                                 |                    |           |              |                           |     |        |                          |
| 33816     | Meldung 5 Par 1                                |                    |           |              |                           |     |        |                          |
| 33817     | Meldung 5 Par 2                                |                    |           |              |                           |     |        |                          |
| 33814     | Meldung 5 UnixZeit H                           |                    |           |              |                           |     |        |                          |
| 33815     | Meldung 5 UnixZeit L                           |                    |           |              |                           |     |        |                          |
| 33818     | Meldung 6 Code                                 |                    |           |              |                           |     |        |                          |
| 33821     | Meldung 6 Par 1                                |                    |           |              |                           |     |        |                          |
| 33822     | Meldung 6 Par 2                                |                    |           |              |                           |     |        |                          |
| 33819     | Meldung 6 UnixZeit H                           |                    |           |              |                           |     |        |                          |
| 33820     | Meldung 6 UnixZeit L                           |                    |           |              |                           |     |        |                          |
| 33823     | Meldung 7 Code                                 |                    |           |              |                           |     |        |                          |
| 33826     | Meldung 7 Par 1                                |                    |           |              |                           |     |        |                          |
| 33827     | Meldung 7 Par 2                                |                    |           |              |                           |     |        |                          |
| 33824     | Meldung 7 UnixZeit H                           |                    |           |              |                           |     |        |                          |
| 33825     | Meldung 7 UnixZeit L                           |                    |           |              |                           |     |        |                          |
| 33828     | Meldung 8 Code                                 |                    |           |              |                           |     |        |                          |
| 33831     | Meldung 8 Par 1                                |                    |           |              |                           |     |        |                          |
| 33832     | Meldung 8 Par 2                                |                    |           |              |                           |     |        |                          |
| 33829     | Meldung 8 UnixZeit H                           |                    |           |              |                           |     |        |                          |
| 33830     | Meldung 8 UnixZeit L                           |                    |           |              |                           |     |        |                          |
| 33833     | Meldung 9 Code                                 |                    |           |              |                           |     |        |                          |
| 33836     | Meldung 9 Par 1                                |                    |           |              |                           |     |        |                          |
| 33837     | Meldung 9 Par 2                                |                    |           |              |                           |     |        |                          |
| 33834     | Meldung 9 UnixZeit H                           |                    |           |              |                           |     |        |                          |
| 33835     | Meldung 9 UnixZeit L                           |                    |           |              |                           |     |        |                          |

# Holding Register

| Adresse | Solvis Beschreibung                     | Unterstützt seit V | Sensortyp | Conf.-Option | Bemerkung                           | Min  | Max   | Einheit  |
| ------- | --------------------------------------- | ------------------ | --------- | ------------ | ----------------------------------- | ---- | ----- | -------- |
| 838     | WP hybrid Warmwasser Bivalenztemperatur | 2.0.0              | 0         | 4            | #173, read only!                    | -20  | 40    | °C       |
| 839     | WP hybrid Heizung Bivalenztemperatur    | 2.0.0              | 0         | 4            | #173, read only!                    | -20  | 20    | °C       |
| 1542    | Solar sekundär Drehzahl max             | 3.0.0              | 2         | 3            | SC3 only, writable                  | 0    | 100   | %        |
| 1543    | Solar sekundär Drehzahl min             | 3.0.0              | 2         | 3            | SC3 only, writable                  | 0    | 100   | %        |
| 1798    | Solar primär Drehzahl max               | 3.0.0              | 2         | 3            | SC3 only, writable                  | 0    | 100   | %        |
| 1799    | Solar primär Drehzahl min               | 3.0.0              | 2         | 3            | SC3 only, writable                  | 0    | 100   | %        |
| 2304    | WW Modus                                | 3.0.0              | 0         | 0            | SC3 only; Rohwert ohne Enum; ParamDB remote=false; standardmäßig deaktiviert | 0 | 32767 |          |
| 2305    | WW Sollwert                             | 0.9                | 2         | 0            |                                     | 10   | 65    | °C       |
| 2322    | WW Nachheizung Start                    | 1.1.1              | 3         | 0            | SC-3-Datenbankadresse; Spezifikation nennt fälschlich 2328 | 0 | 2 |          |
| 2817    | HKR1 WW Vorrang                         | 1.0.0              | 3         | 0            |                                     | 0    | 1     | aus/ein  |
| 2818    | HKR1 Betriebsart                        | 1.0.0              | 1         | 0            |                                     | 2    | 7     |          |
| 2819    | HKR1 Vorlaufart                         | 1.0.0              | 0         | 0            | not in Solvis Documentation; #339   | 0    | 1     |          |
| 2820    | HKR1 Fix Temperatur Tag                 | 1.0.0              | 2         | 0            |                                     | 5    | 75    | °C       |
| 2821    | HKR1 Fix Absenktemperatur               | 1.0.0              | 2         | 0            |                                     | 5    | 75    | °C       |
| 2822    | HKR1 Heizkurve Tag Temperatur 1         | 1.0.0              | 2         | 0            |                                     | 5    | 50    | °C       |
| 2823    | HKR1 Heizkurve Tag Temperatur 2         | 1.0.0              | 2         | 0            |                                     | 5    | 30    | °C       |
| 2824    | HKR1 Heizkurve Tag Temperatur 3         | 1.0.0              | 2         | 0            |                                     | 5    | 30    | °C       |
| 2825    | HKR1 Heizkurve Absenktemperatur         | 1.0.0              | 2         | 0            |                                     | 5    | 30    | °C       |
| 2826    | HKR1 Heizkurve Steilheit                | 1.0.0              | 2         | 0            | SC-3-Datenbank: Skalierung 0,01; Spezifikation nennt 2832 | 20 | 250 | 0,01 |
| 2852    | HKR1 Urlaub zu Hause Temperatur         | 3.0.0              | 2         | 0            | Entity `hkr1_vacation_home_temp`; SC3 only, writable | 0 | 30 | °C |
| 2853    | HKR1 Urlaub zu Hause Dauer              | 3.0.0              | 2         | 0            | Entity `hkr1_vacation_home_duration`; SC3 only, writable | 0 | 31 | Tag |
| 2854    | HKR1 Urlaub zu Hause Heizen Start       | 3.0.0              | 2         | 0            | Entity `hkr1_vacation_home_heating_start`; 15-min resolution | 0 | 95 | 0,25h |
| 2855    | HKR1 Urlaub zu Hause Heizen Stop        | 3.0.0              | 2         | 0            | Entity `hkr1_vacation_home_heating_stop`; 15-min resolution | 0 | 95 | 0,25h |
| 2856    | HKR1 Urlaub auswärts Temperatur         | 3.0.0              | 2         | 0            | Entity `hkr1_vacation_away_temp`; SC3 only, writable | 0 | 30 | °C |
| 2857    | HKR1 Urlaub auswärts bis Tag            | 3.0.0              | 2         | 0            | Entity `hkr1_vacation_away_return_day`; SC3 only, writable | 1 | 31 | Tag |
| 2858    | HKR1 Urlaub auswärts bis Monat          | 3.0.0              | 2         | 0            | Entity `hkr1_vacation_away_return_month`; SC3 only, writable | 1 | 12 | Monat |
| 2859    | HKR1 Urlaub auswärts bis Jahr           | 3.0.0              | 2         | 0            | Entity `hkr1_vacation_away_return_year`; SC3 only, writable | 2006 | 2099 | Jahr |
| 3073    | HKR2 WW Vorrang                         | 1.0.0              | 3         | 0            |                                     | 0    | 1     | aus/ein  |
| 3074    | HKR2 Betriebsart                        | 1.0.0              | 1         | 0            |                                     | 2    | 7     |          |
| 3075    | HKR2 Vorlaufart                         | 1.0.0              | 0         | 0            | not in Solvis Documentation; #339   | 0    | 1     |          |
| 3076    | HKR2 Fix Temperatur Tag                 | 1.0.0              | 2         | 0            |                                     | 5    | 75    | °C       |
| 3077    | HKR2 Fix Absenktemperatur               | 1.0.0              | 2         | 0            |                                     | 5    | 75    | °C       |
| 3078    | HKR2 Heizkurve Tag Temperatur 1         | 1.0.0              | 2         | 0            |                                     | 5    | 50    | °C       |
| 3079    | HKR2 Heizkurve Tag Temperatur 2         | 1.0.0              | 2         | 0            |                                     | 5    | 30    | °C       |
| 3080    | HKR2 Heizkurve Tag Temperatur 3         | 1.0.0              | 2         | 0            |                                     | 5    | 30    | °C       |
| 3081    | HKR2 Heizkurve Absenktemperatur         | 1.0.0              | 2         | 0            |                                     | 5    | 30    | °C       |
| 3082    | HKR2 Heizkurve Steilheit                | 1.0.0              | 2         | 1            | SC-3-Datenbank: Skalierung 0,01; Spezifikation nennt 3088; Schreibrechtangaben weichen ab | 20 | 250 | 0,01 |
| 3108    | HKR2 Urlaub zu Hause Temperatur         | 3.0.0              | 2         | 1            | Entity `hkr2_vacation_home_temp`; SC3 only, writable | 0 | 30 | °C |
| 3109    | HKR2 Urlaub zu Hause Dauer              | 3.0.0              | 2         | 1            | Entity `hkr2_vacation_home_duration`; SC3 only, writable | 0 | 31 | Tag |
| 3110    | HKR2 Urlaub zu Hause Heizen Start       | 3.0.0              | 2         | 1            | Entity `hkr2_vacation_home_heating_start`; 15-min resolution | 0 | 95 | 0,25h |
| 3111    | HKR2 Urlaub zu Hause Heizen Stop        | 3.0.0              | 2         | 1            | Entity `hkr2_vacation_home_heating_stop`; 15-min resolution | 0 | 95 | 0,25h |
| 3112    | HKR2 Urlaub auswärts Temperatur         | 3.0.0              | 2         | 1            | Entity `hkr2_vacation_away_temp`; SC3 only, writable | 0 | 30 | °C |
| 3113    | HKR2 Urlaub auswärts bis Tag            | 3.0.0              | 2         | 1            | Entity `hkr2_vacation_away_return_day`; SC3 only, writable | 1 | 31 | Tag |
| 3114    | HKR2 Urlaub auswärts bis Monat          | 3.0.0              | 2         | 1            | Entity `hkr2_vacation_away_return_month`; SC3 only, writable | 1 | 12 | Monat |
| 3115    | HKR2 Urlaub auswärts bis Jahr           | 3.0.0              | 2         | 1            | Entity `hkr2_vacation_away_return_year`; SC3 only, writable | 2006 | 2099 | Jahr |
| 3329    | HKR3 WW Vorrang                         | 1.0.0              | 3         | 0            |                                     | 0    | 1     | aus/ein  |
| 3330    | HKR3 Betriebsart                        | 1.0.0              | 1         | 0            |                                     | 2    | 7     |          |
| 3331    | HKR3 Vorlaufart                         | 1.0.0              | 0         | 0            | not in Solvis Documentation ; #339  | 0    | 1     |          |
| 3332    | HKR3 Fix Temperatur Tag                 | 1.0.0              | 2         | 0            |                                     | 5    | 75    | °C       |
| 3333    | HKR3 Fix Absenktemperatur               | 1.0.0              | 2         | 0            |                                     | 5    | 75    | °C       |
| 3334    | HKR3 Heizkurve Tag Temperatur 1         | 1.0.0              | 2         | 0            |                                     | 5    | 50    | °C       |
| 3335    | HKR3 Heizkurve Tag Temperatur 2         | 1.0.0              | 2         | 0            |                                     | 5    | 30    | °C       |
| 3336    | HKR3 Heizkurve Tag Temperatur 3         | 1.0.0              | 2         | 0            |                                     | 5    | 30    | °C       |
| 3337    | HKR3 Heizkurve Absenktemperatur         | 1.0.0              | 2         | 0            |                                     | 5    | 30    | °C       |
| 3338    | HKR3 Heizkurve Steilheit                | 1.0.0              | 2         | 2            | SC-3-Datenbank: Skalierung 0,01; Spezifikation nennt 3344; Schreibrechtangaben weichen ab | 20 | 250 | 0,01 |
| 3364    | HKR3 Urlaub zu Hause Temperatur         | 3.0.0              | 2         | 2            | Entity `hkr3_vacation_home_temp`; SC3 only, writable | 0 | 30 | °C |
| 3365    | HKR3 Urlaub zu Hause Dauer              | 3.0.0              | 2         | 2            | Entity `hkr3_vacation_home_duration`; SC3 only, writable | 0 | 31 | Tag |
| 3366    | HKR3 Urlaub zu Hause Heizen Start       | 3.0.0              | 2         | 2            | Entity `hkr3_vacation_home_heating_start`; 15-min resolution | 0 | 95 | 0,25h |
| 3367    | HKR3 Urlaub zu Hause Heizen Stop        | 3.0.0              | 2         | 2            | Entity `hkr3_vacation_home_heating_stop`; 15-min resolution | 0 | 95 | 0,25h |
| 3368    | HKR3 Urlaub auswärts Temperatur         | 3.0.0              | 2         | 2            | Entity `hkr3_vacation_away_temp`; SC3 only, writable | 0 | 30 | °C |
| 3369    | HKR3 Urlaub auswärts bis Tag            | 3.0.0              | 2         | 2            | Entity `hkr3_vacation_away_return_day`; SC3 only, writable | 1 | 31 | Tag |
| 3370    | HKR3 Urlaub auswärts bis Monat          | 3.0.0              | 2         | 2            | Entity `hkr3_vacation_away_return_month`; SC3 only, writable | 1 | 12 | Monat |
| 3371    | HKR3 Urlaub auswärts bis Jahr           | 3.0.0              | 2         | 2            | Entity `hkr3_vacation_away_return_year`; SC3 only, writable | 2006 | 2099 | Jahr |
| 33543   | Leistung Solarthermie                   | 1.1.3              | 0         | 3            | not in Solvis Documentation         | 0    |       | kW       |
| 33544   | Wärmepumpe Leistung                     | 0.9                | 0         | 4            | not in Solvis Documentation         |      |       | kW       |
| 33545   | Elektrische Wärmepumpenleistung         | 0.9                | 0         | 4            | not in Solvis Documentation         |      |       | kW       |
| 34048   | Wochenplan HK 1 Tag 1 Start 0           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34049   | Wochenplan HK 1 Tag 1 Stop 0            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34050   | Wochenplan HK 1 Tag 1 Start 1           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34051   | Wochenplan HK 1 Tag 1 Stop 1            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34052   | Wochenplan HK 1 Tag 1 Start 2           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34053   | Wochenplan HK 1 Tag 1 Stop 2            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34054   | Wochenplan HK 1 Tag 2 Start 0           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34055   | Wochenplan HK 1 Tag 2 Stop 0            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34056   | Wochenplan HK 1 Tag 2 Start 1           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34057   | Wochenplan HK 1 Tag 2 Stop 1            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34058   | Wochenplan HK 1 Tag 2 Start 2           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34059   | Wochenplan HK 1 Tag 2 Stop 2            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34060   | Wochenplan HK 1 Tag 3 Start 0           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34061   | Wochenplan HK 1 Tag 3 Stop 0            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34062   | Wochenplan HK 1 Tag 3 Start 1           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34063   | Wochenplan HK 1 Tag 3 Stop 1            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34064   | Wochenplan HK 1 Tag 3 Start 2           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34065   | Wochenplan HK 1 Tag 3 Stop 2            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34066   | Wochenplan HK 1 Tag 4 Start 0           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34067   | Wochenplan HK 1 Tag 4 Stop 0            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34068   | Wochenplan HK 1 Tag 4 Start 1           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34069   | Wochenplan HK 1 Tag 4 Stop 1            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34070   | Wochenplan HK 1 Tag 4 Start 2           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34071   | Wochenplan HK 1 Tag 4 Stop 2            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34072   | Wochenplan HK 1 Tag 5 Start 0           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34073   | Wochenplan HK 1 Tag 5 Stop 0            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34074   | Wochenplan HK 1 Tag 5 Start 1           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34075   | Wochenplan HK 1 Tag 5 Stop 1            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34076   | Wochenplan HK 1 Tag 5 Start 2           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34077   | Wochenplan HK 1 Tag 5 Stop 2            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34078   | Wochenplan HK 1 Tag 6 Start 0           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34079   | Wochenplan HK 1 Tag 6 Stop 0            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34080   | Wochenplan HK 1 Tag 6 Start 1           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34081   | Wochenplan HK 1 Tag 6 Stop 1            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34082   | Wochenplan HK 1 Tag 6 Start 2           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34083   | Wochenplan HK 1 Tag 6 Stop 2            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34084   | Wochenplan HK 1 Tag 7 Start 0           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34085   | Wochenplan HK 1 Tag 7 Stop 0            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34086   | Wochenplan HK 1 Tag 7 Start 1           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34087   | Wochenplan HK 1 Tag 7 Stop 1            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34088   | Wochenplan HK 1 Tag 7 Start 2           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34089   | Wochenplan HK 1 Tag 7 Stop 2            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34090   | Wochenplan HK 2 Tag 1 Start 0           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34091   | Wochenplan HK 2 Tag 1 Stop 0            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34092   | Wochenplan HK 2 Tag 1 Start 1           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34093   | Wochenplan HK 2 Tag 1 Stop 1            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34094   | Wochenplan HK 2 Tag 1 Start 2           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34095   | Wochenplan HK 2 Tag 1 Stop 2            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34096   | Wochenplan HK 2 Tag 2 Start 0           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34097   | Wochenplan HK 2 Tag 2 Stop 0            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34098   | Wochenplan HK 2 Tag 2 Start 1           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34099   | Wochenplan HK 2 Tag 2 Stop 1            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34100   | Wochenplan HK 2 Tag 2 Start 2           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34101   | Wochenplan HK 2 Tag 2 Stop 2            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34102   | Wochenplan HK 2 Tag 3 Start 0           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34103   | Wochenplan HK 2 Tag 3 Stop 0            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34104   | Wochenplan HK 2 Tag 3 Start 1           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34105   | Wochenplan HK 2 Tag 3 Stop 1            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34106   | Wochenplan HK 2 Tag 3 Start 2           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34107   | Wochenplan HK 2 Tag 3 Stop 2            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34108   | Wochenplan HK 2 Tag 4 Start 0           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34109   | Wochenplan HK 2 Tag 4 Stop 0            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34110   | Wochenplan HK 2 Tag 4 Start 1           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34111   | Wochenplan HK 2 Tag 4 Stop 1            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34112   | Wochenplan HK 2 Tag 4 Start 2           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34113   | Wochenplan HK 2 Tag 4 Stop 2            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34114   | Wochenplan HK 2 Tag 5 Start 0           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34115   | Wochenplan HK 2 Tag 5 Stop 0            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34116   | Wochenplan HK 2 Tag 5 Start 1           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34117   | Wochenplan HK 2 Tag 5 Stop 1            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34118   | Wochenplan HK 2 Tag 5 Start 2           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34119   | Wochenplan HK 2 Tag 5 Stop 2            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34120   | Wochenplan HK 2 Tag 6 Start 0           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34121   | Wochenplan HK 2 Tag 6 Stop 0            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34122   | Wochenplan HK 2 Tag 6 Start 1           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34123   | Wochenplan HK 2 Tag 6 Stop 1            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34124   | Wochenplan HK 2 Tag 6 Start 2           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34125   | Wochenplan HK 2 Tag 6 Stop 2            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34126   | Wochenplan HK 2 Tag 7 Start 0           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34127   | Wochenplan HK 2 Tag 7 Stop 0            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34128   | Wochenplan HK 2 Tag 7 Start 1           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34129   | Wochenplan HK 2 Tag 7 Stop 1            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34130   | Wochenplan HK 2 Tag 7 Start 2           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34131   | Wochenplan HK 2 Tag 7 Stop 2            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34132   | Wochenplan HK 3 Tag 1 Start 0           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34133   | Wochenplan HK 3 Tag 1 Stop 0            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34134   | Wochenplan HK 3 Tag 1 Start 1           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34135   | Wochenplan HK 3 Tag 1 Stop 1            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34136   | Wochenplan HK 3 Tag 1 Start 2           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34137   | Wochenplan HK 3 Tag 1 Stop 2            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34138   | Wochenplan HK 3 Tag 2 Start 0           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34139   | Wochenplan HK 3 Tag 2 Stop 0            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34140   | Wochenplan HK 3 Tag 2 Start 1           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34141   | Wochenplan HK 3 Tag 2 Stop 1            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34142   | Wochenplan HK 3 Tag 2 Start 2           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34143   | Wochenplan HK 3 Tag 2 Stop 2            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34144   | Wochenplan HK 3 Tag 3 Start 0           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34145   | Wochenplan HK 3 Tag 3 Stop 0            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34146   | Wochenplan HK 3 Tag 3 Start 1           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34147   | Wochenplan HK 3 Tag 3 Stop 1            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34148   | Wochenplan HK 3 Tag 3 Start 2           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34149   | Wochenplan HK 3 Tag 3 Stop 2            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34150   | Wochenplan HK 3 Tag 4 Start 0           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34151   | Wochenplan HK 3 Tag 4 Stop 0            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34152   | Wochenplan HK 3 Tag 4 Start 1           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34153   | Wochenplan HK 3 Tag 4 Stop 1            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34154   | Wochenplan HK 3 Tag 4 Start 2           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34155   | Wochenplan HK 3 Tag 4 Stop 2            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34156   | Wochenplan HK 3 Tag 5 Start 0           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34157   | Wochenplan HK 3 Tag 5 Stop 0            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34158   | Wochenplan HK 3 Tag 5 Start 1           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34159   | Wochenplan HK 3 Tag 5 Stop 1            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34160   | Wochenplan HK 3 Tag 5 Start 2           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34161   | Wochenplan HK 3 Tag 5 Stop 2            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34162   | Wochenplan HK 3 Tag 6 Start 0           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34163   | Wochenplan HK 3 Tag 6 Stop 0            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34164   | Wochenplan HK 3 Tag 6 Start 1           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34165   | Wochenplan HK 3 Tag 6 Stop 1            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34166   | Wochenplan HK 3 Tag 6 Start 2           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34167   | Wochenplan HK 3 Tag 6 Stop 2            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34168   | Wochenplan HK 3 Tag 7 Start 0           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34169   | Wochenplan HK 3 Tag 7 Stop 0            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34170   | Wochenplan HK 3 Tag 7 Start 1           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34171   | Wochenplan HK 3 Tag 7 Stop 1            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34172   | Wochenplan HK 3 Tag 7 Start 2           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34173   | Wochenplan HK 3 Tag 7 Stop 2            |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34174   | Wochenplan HK WW Tag 1 Start 0          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34175   | Wochenplan HK WW Tag 1 Stop 0           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34176   | Wochenplan HK WW Tag 1 Start 1          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34177   | Wochenplan HK WW Tag 1 Stop 1           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34178   | Wochenplan HK WW Tag 1 Start 2          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34179   | Wochenplan HK WW Tag 1 Stop 2           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34180   | Wochenplan HK WW Tag 2 Start 0          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34181   | Wochenplan HK WW Tag 2 Stop 0           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34182   | Wochenplan HK WW Tag 2 Start 1          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34183   | Wochenplan HK WW Tag 2 Stop 1           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34184   | Wochenplan HK WW Tag 2 Start 2          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34185   | Wochenplan HK WW Tag 2 Stop 2           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34186   | Wochenplan HK WW Tag 3 Start 0          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34187   | Wochenplan HK WW Tag 3 Stop 0           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34188   | Wochenplan HK WW Tag 3 Start 1          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34189   | Wochenplan HK WW Tag 3 Stop 1           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34190   | Wochenplan HK WW Tag 3 Start 2          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34191   | Wochenplan HK WW Tag 3 Stop 2           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34192   | Wochenplan HK WW Tag 4 Start 0          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34193   | Wochenplan HK WW Tag 4 Stop 0           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34194   | Wochenplan HK WW Tag 4 Start 1          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34195   | Wochenplan HK WW Tag 4 Stop 1           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34196   | Wochenplan HK WW Tag 4 Start 2          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34197   | Wochenplan HK WW Tag 4 Stop 2           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34198   | Wochenplan HK WW Tag 5 Start 0          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34199   | Wochenplan HK WW Tag 5 Stop 0           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34200   | Wochenplan HK WW Tag 5 Start 1          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34201   | Wochenplan HK WW Tag 5 Stop 1           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34202   | Wochenplan HK WW Tag 5 Start 2          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34203   | Wochenplan HK WW Tag 5 Stop 2           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34204   | Wochenplan HK WW Tag 6 Start 0          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34205   | Wochenplan HK WW Tag 6 Stop 0           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34206   | Wochenplan HK WW Tag 6 Start 1          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34207   | Wochenplan HK WW Tag 6 Stop 1           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34208   | Wochenplan HK WW Tag 6 Start 2          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34209   | Wochenplan HK WW Tag 6 Stop 2           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34210   | Wochenplan HK WW Tag 7 Start 0          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34211   | Wochenplan HK WW Tag 7 Stop 0           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34212   | Wochenplan HK WW Tag 7 Start 1          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34213   | Wochenplan HK WW Tag 7 Stop 1           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34214   | Wochenplan HK WW Tag 7 Start 2          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34215   | Wochenplan HK WW Tag 7 Stop 2           |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34216   | Wochenplan HK Zirk Tag 1 Start 0        |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34217   | Wochenplan HK Zirk Tag 1 Stop 0         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34218   | Wochenplan HK Zirk Tag 1 Start 1        |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34219   | Wochenplan HK Zirk Tag 1 Stop 1         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34220   | Wochenplan HK Zirk Tag 1 Start 2        |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34221   | Wochenplan HK Zirk Tag 1 Stop 2         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34222   | Wochenplan HK Zirk Tag 2 Start 0        |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34223   | Wochenplan HK Zirk Tag 2 Stop 0         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34224   | Wochenplan HK Zirk Tag 2 Start 1        |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34225   | Wochenplan HK Zirk Tag 2 Stop 1         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34226   | Wochenplan HK Zirk Tag 2 Start 2        |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34227   | Wochenplan HK Zirk Tag 2 Stop 2         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34228   | Wochenplan HK Zirk Tag 3 Start 0        |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34229   | Wochenplan HK Zirk Tag 3 Stop 0         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34230   | Wochenplan HK Zirk Tag 3 Start 1        |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34231   | Wochenplan HK Zirk Tag 3 Stop 1         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34232   | Wochenplan HK Zirk Tag 3 Start 2        |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34233   | Wochenplan HK Zirk Tag 3 Stop 2         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34234   | Wochenplan HK Zirk Tag 4 Start 0        |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34235   | Wochenplan HK Zirk Tag 4 Stop 0         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34236   | Wochenplan HK Zirk Tag 4 Start 1        |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34237   | Wochenplan HK Zirk Tag 4 Stop 1         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34238   | Wochenplan HK Zirk Tag 4 Start 2        |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34239   | Wochenplan HK Zirk Tag 4 Stop 2         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34240   | Wochenplan HK Zirk Tag 5 Start 0        |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34241   | Wochenplan HK Zirk Tag 5 Stop 0         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34242   | Wochenplan HK Zirk Tag 5 Start 1        |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34243   | Wochenplan HK Zirk Tag 5 Stop 1         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34244   | Wochenplan HK Zirk Tag 5 Start 2        |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34245   | Wochenplan HK Zirk Tag 5 Stop 2         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34246   | Wochenplan HK Zirk Tag 6 Start 0        |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34247   | Wochenplan HK Zirk Tag 6 Stop 0         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34248   | Wochenplan HK Zirk Tag 6 Start 1        |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34249   | Wochenplan HK Zirk Tag 6 Stop 1         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34250   | Wochenplan HK Zirk Tag 6 Start 2        |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34251   | Wochenplan HK Zirk Tag 6 Stop 2         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34252   | Wochenplan HK Zirk Tag 7 Start 0        |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34253   | Wochenplan HK Zirk Tag 7 Stop 0         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34254   | Wochenplan HK Zirk Tag 7 Start 1        |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34255   | Wochenplan HK Zirk Tag 7 Stop 1         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34256   | Wochenplan HK Zirk Tag 7 Start 2        |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34257   | Wochenplan HK Zirk Tag 7 Stop 2         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34258   | Wochenplan HK Eco Tag 1 Start 0         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34259   | Wochenplan HK Eco Tag 1 Stop 0          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34260   | Wochenplan HK Eco Tag 1 Start 1         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34261   | Wochenplan HK Eco Tag 1 Stop 1          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34262   | Wochenplan HK Eco Tag 1 Start 2         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34263   | Wochenplan HK Eco Tag 1 Stop 2          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34264   | Wochenplan HK Eco Tag 2 Start 0         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34265   | Wochenplan HK Eco Tag 2 Stop 0          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34266   | Wochenplan HK Eco Tag 2 Start 1         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34267   | Wochenplan HK Eco Tag 2 Stop 1          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34268   | Wochenplan HK Eco Tag 2 Start 2         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34269   | Wochenplan HK Eco Tag 2 Stop 2          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34270   | Wochenplan HK Eco Tag 3 Start 0         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34271   | Wochenplan HK Eco Tag 3 Stop 0          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34272   | Wochenplan HK Eco Tag 3 Start 1         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34273   | Wochenplan HK Eco Tag 3 Stop 1          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34274   | Wochenplan HK Eco Tag 3 Start 2         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34275   | Wochenplan HK Eco Tag 3 Stop 2          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34276   | Wochenplan HK Eco Tag 4 Start 0         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34277   | Wochenplan HK Eco Tag 4 Stop 0          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34278   | Wochenplan HK Eco Tag 4 Start 1         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34279   | Wochenplan HK Eco Tag 4 Stop 1          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34280   | Wochenplan HK Eco Tag 4 Start 2         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34281   | Wochenplan HK Eco Tag 4 Stop 2          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34282   | Wochenplan HK Eco Tag 5 Start 0         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34283   | Wochenplan HK Eco Tag 5 Stop 0          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34284   | Wochenplan HK Eco Tag 5 Start 1         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34285   | Wochenplan HK Eco Tag 5 Stop 1          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34286   | Wochenplan HK Eco Tag 5 Start 2         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34287   | Wochenplan HK Eco Tag 5 Stop 2          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34288   | Wochenplan HK Eco Tag 6 Start 0         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34289   | Wochenplan HK Eco Tag 6 Stop 0          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34290   | Wochenplan HK Eco Tag 6 Start 1         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34291   | Wochenplan HK Eco Tag 6 Stop 1          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34292   | Wochenplan HK Eco Tag 6 Start 2         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34293   | Wochenplan HK Eco Tag 6 Stop 2          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34294   | Wochenplan HK Eco Tag 7 Start 0         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34295   | Wochenplan HK Eco Tag 7 Stop 0          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34296   | Wochenplan HK Eco Tag 7 Start 1         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34297   | Wochenplan HK Eco Tag 7 Stop 1          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34298   | Wochenplan HK Eco Tag 7 Start 2         |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34299   | Wochenplan HK Eco Tag 7 Stop 2          |                    |           |              |                                     | 0    | 95    | 0,25h    |
| 34304   | Raumtemperatur 1                        | 1.0.0              | 0         | 0            |                                     |      |       | 0,1°C    |
| 34305   | Raumtemperatur 2                        | 1.0.0              | 0         | 1            |                                     |      |       | 0,1°C    |
| 34306   | Raumtemperatur 3                        | 1.0.0              | 0         | 2            |                                     |      |       | 0,1°C    |

# SC-3 Rohregister

Die folgenden 462 bislang nicht abgebildeten lesbaren Register aus der SC-3-Datenbank werden ab Version 3.0.0 als Diagnose-Sensoren bereitgestellt. Ihre Entity-IDs folgen dem Muster `sc3_register_<address>` und sind standardmäßig deaktiviert, um unnötige Modbus-Abfragen zu vermeiden. Die Werte werden als unskalierte 16-Bit-Rohwerte (0–65535) ausgegeben; da die Quelldatenbank manche Bedeutungen als unklar, eingeschränkt oder abweichend kennzeichnet, werden keine Einheiten oder inhaltlichen Umrechnungen angewendet. Weitere 147 Geräte-Register werden als benannte Diagnose-Sensoren geführt; bereits vorhandene Solar-, Warmwasser-, HKR- und Messwert-Entitäten werden nicht dupliziert.

| Adressen                                      | Registergruppe (SC-3-Datenbank) | Entity-Muster             | Polling | Hinweis                         |
| --------------------------------------------- | ------------------------------- | ------------------------- | ------- | ------------------------------- |
| 3–8, 10–14, 19–26, 28–33                      | Systemeinstellungen             | `sc3_register_<address>` | slow    | SC3-only, standardmäßig deaktiviert |
| 256–270, 272–325                              | Sonstiges                       | `sc3_register_<address>` | slow    | SC3-only, standardmäßig deaktiviert |
| 512–513                                       | Meldungen                       | `sc3_register_<address>` | slow    | SC3-only, standardmäßig deaktiviert |
| 768–786, 788–811, 816–818, 826–827, 829–834, 840–848, 850, 854–857, 870–872, 876–889, 891–950, 952–988 | Wärmeerzeuger 1 | `sc3_register_<address>` | slow | SC3-only, standardmäßig deaktiviert |
| 1032–1044                                     | Wärmeerzeuger 2                 | `sc3_register_<address>` | slow    | SC3-only, standardmäßig deaktiviert |
| 2048, 2050–2054                               | Zirkulation                     | `sc3_register_<address>` | slow    | SC3-only, standardmäßig deaktiviert |
| 2560–2567                                     | Heizkreise allgemein            | `sc3_register_<address>` | slow    | SC3-only, standardmäßig deaktiviert |
| 3584–3633                                     | Ausgänge                        | `sc3_register_<address>` | slow    | SC3-only, standardmäßig deaktiviert |
| 3841–3844, 3846–3849, 3851–3854, 3856–3859, 3861–3864, 3866–3870 | Analoge Ausgänge | `sc3_register_<address>` | slow | SC3-only, standardmäßig deaktiviert |
| 4096–4116                                     | Eingänge                        | `sc3_register_<address>` | slow    | SC3-only, standardmäßig deaktiviert |
| 4352–4545                                     | Modbus / Smart Energy           | `sc3_register_<address>` | slow    | SC3-only, standardmäßig deaktiviert |
| 33542, 33551, 33554–33556                     | Metering                        | `sc3_register_<address>` | slow    | SC3-only, standardmäßig deaktiviert |
| 34560–34567                                   | Smart Energy                    | `sc3_register_<address>` | slow    | SC3-only, standardmäßig deaktiviert |

Die angegebenen Intervalle kennzeichnen Quellgruppen; Adressen, die in der folgenden Tabelle benannt sind, erhalten keinen zusätzlichen `sc3_register_<address>`-Sensor. Die tatsächlich verbleibenden generischen Rohsensoren sind standardmäßig deaktiviert.

# SC-3-Geräte-Register als benannte Sensoren

Die folgenden bislang generischen, lesbaren Register mit den Tags „Wärmepumpe“, „Solvis Lea“, „Solo / Fremd & Festbrennstoffkessel“ und „Gas / Öl-Brenner“ werden ab Version 3.0.0 als SC3-only-Diagnosesensoren geführt. Sie sind standardmäßig deaktiviert und werden langsam abgefragt. Adressen, die bereits eine benannte Entität haben, bleiben dort abgebildet; nicht vorhandene Register und unklare Skalierungen werden nicht erfunden. Einheiten mit Faktor sind entsprechend umgerechnet; „Rohwert“ bezeichnet fehlende oder widersprüchliche Skalierung.

Die Präfixe `solvis_lea_` und `solvis_mia_` kennzeichnen Wärmepumpenregister, die zusätzlich den Tags „Solvis Lea“ bzw. „Solvis Mia“ zugeordnet sind. `heatpump_` kennzeichnet weitere Wärmepumpenregister; `burner_` steht für Gas-/Öl-Brenner. Die `solid_fuel_boiler_*`-Register an 1034–1040 sind in der Quelldatenbank sowohl Gas-/Öl-Brennern als auch Festbrennstoffkesseln zugeordnet. `foreign_boiler_*`, `lino_*`, `lino_or_foreign_boiler_*` und `external_heat_request_*` sind dem Tag „Solo / Fremd & Festbrennstoffkessel“ zugeordnet.

Die in den Trefferlisten aufgeführten Adressen 187 und 890 sind laut Datenbank nicht vorhanden und werden nicht abgefragt. Adresse 33042 wird gemäß aktivem Code in mV benannt; die offizielle Spezifikation nennt abweichend 0,1 V. Diese Diagnosewerte bleiben nur lesbar.

| Adresse | Internal name | Einheit / Skalierung |
| ------: | :------------ | :------------------- |
| 6 | `sc3_seconds_logging_selection` | # |
| 19 | `solvis_lea_modbus_rtu_address` | # |
| 20 | `solvis_lea_modbus_parity` | # |
| 21 | `solvis_lea_modbus_baud_rate` | # |
| 26 | `solvis_lea_console_logging` | # |
| 264 | `external_heat_request_temperature` | °C |
| 265 | `external_heat_request_hysteresis` | K |
| 278 | `burner_release_during_lockout` | # |
| 769 | `burner_heating_buffer_start_delta` | K |
| 770 | `burner_heating_buffer_stop_delta` | K |
| 771 | `burner_heating_minimum_runtime` | s |
| 779 | `burner_stage_2_start_delta` | K |
| 780 | `burner_stage_2_stop_delta` | K |
| 781 | `burner_modulation_minimum_temperature` | °C |
| 782 | `burner_modulation_minimum_voltage` | 0,1 V |
| 783 | `burner_modulation_maximum_temperature` | °C |
| 784 | `burner_modulation_maximum_voltage` | 0,1 V |
| 788 | `burner_flue_gas_length_compensation` | % |
| 793 | `foreign_boiler_temperature_regulator_p` | 0,01 |
| 794 | `foreign_boiler_temperature_regulator_i` | 0,001 |
| 795 | `foreign_boiler_temperature_regulator_d` | 0,01 |
| 796 | `foreign_boiler_storage_temperature_regulator_p` | 0,01 |
| 797 | `foreign_boiler_storage_temperature_regulator_i` | 0,001 |
| 798 | `foreign_boiler_storage_temperature_regulator_d` | 0,01 |
| 801 | `burner_stage_2_enable` | # |
| 802 | `burner_stage_2_delay` | s |
| 803 | `burner_manual_off` | # |
| 810 | `solvis_lea_hot_water_charging_pump_offset` | K |
| 811 | `solvis_lea_charging_pump_afterrun` | s (ParamDB) |
| 816 | `solvis_lea_max_return_temperature` | °C |
| 817 | `solvis_lea_hot_water_support_after` | min |
| 818 | `solvis_lea_heating_support_after` | min |
| 826 | `solvis_lea_compressor_idle_time` | s |
| 827 | `solvis_lea_minimum_heatpump_output` | kW |
| 829 | `solvis_lea_hot_water_heatpump_output` | kW |
| 830 | `solvis_lea_heatpump_frost_protection_temperature` | °C |
| 831 | `solvis_lea_frost_protection_outdoor_temperature` | °C |
| 832 | `solvis_lea_heating_charging_pump_offset` | K |
| 833 | `lino_charging_pump_regulation_time` | s |
| 834 | `solvis_lea_silent_mode` | # |
| 840 | `solvis_lea_hot_water_buffer_start_delta` | K |
| 841 | `solvis_lea_hot_water_buffer_stop_delta` | K |
| 842 | `solvis_lea_heating_buffer_start_delta` | K |
| 843 | `solvis_lea_heating_buffer_stop_delta` | K |
| 844 | `solvis_lea_flags_raw` | # (Rohwert) |
| 845 | `solvis_lea_silent_compressor_speed` | % |
| 846 | `solvis_lea_heating_pump_regulator_p` | 0,01 |
| 847 | `solvis_lea_heating_pump_regulator_i` | 0,001 |
| 848 | `solvis_lea_heating_pump_regulator_d` | 0,01 |
| 850 | `solvis_lea_charging_pump_flow_min` | 0,1 L/min |
| 854 | `solvis_lea_charging_pump_flow_max` | 0,1 L/min |
| 855 | `solvis_lea_heating_start_flow` | 0,1 L/min |
| 856 | `solvis_lea_heating_flow_override_max` | 0,1 L/min |
| 857 | `solvis_lea_heating_temperature_override_max` | 0,1 K |
| 870 | `solvis_lea_heating_pump_controller_p` | 0,01 |
| 871 | `solvis_lea_heating_pump_controller_i` | 0,001 |
| 872 | `solvis_lea_heating_pump_controller_d` | 0,01 |
| 876 | `solvis_lea_specific_power_offset` | 0,1 kW |
| 877 | `solvis_lea_temperature_undercoverage` | 0,1 K |
| 878 | `solvis_lea_electric_heating_efficiency` | 0,1 % |
| 879 | `solvis_lea_electric_heater_power_1` | 0,1 kW |
| 880 | `solvis_lea_electric_heater_power_2` | 0,1 kW |
| 881 | `solvis_lea_electric_heater_power_1_eco` | 0,1 kW |
| 882 | `solvis_lea_electric_heater_power_2_eco` | 0,1 kW |
| 883 | `solvis_lea_8kw_bivalence_max_temperature` | °C |
| 884 | `solvis_lea_11_14kw_bivalence_max_temperature` | °C |
| 885 | `solvis_lea_heating_circuit_step_period_raw` | Rohwert (Einheit widersprüchlich) |
| 886 | `solvis_lea_heating_circuit_flow_factor_raw` | Rohwert (Einheit unklar) |
| 887 | `solvis_lea_heating_circuit_flow_change_per_step` | 0,1 L/min |
| 888 | `solvis_lea_heating_target_offset_raw` | Rohwert (Einheit fehlt) |
| 889 | `solvis_lea_type_backup_raw` | unsigned Rohwert |
| 906 | `heatpump_cooling_hkr1_mixer_total_runtime` | s |
| 907 | `heatpump_cooling_hkr1_mixer_cycle_time` | s |
| 908 | `heatpump_cooling_hkr1_mixer_runtime_factor` | # |
| 909 | `heatpump_cooling_charging_pump_flow_min` | 0,1 L/min |
| 910 | `heatpump_cooling_charging_pump_flow_max` | 0,1 L/min |
| 911 | `heatpump_cooling_charging_pump_pwm_min` | 0,1 L/min (Quelle nennt PWM) |
| 912 | `heatpump_cooling_charging_pump_pwm_max` | 0,1 L/min (Quelle nennt PWM) |
| 913 | `solvis_mia_defrost_interval` | min |
| 914 | `solvis_mia_defrost_end_condensing_temperature` | 0,01 °C |
| 915 | `solvis_mia_defrost_relative_delta_threshold` | 0,01 K |
| 916 | `solvis_mia_defrost_absolute_delta_threshold` | 0,01 K |
| 917 | `solvis_mia_max_compressor_speed_during_defrost` | rpm |
| 918 | `solvis_mia_min_compressor_speed_during_defrost` | rpm |
| 919 | `solvis_mia_evaporator_property_index_low_raw` | unsigned Rohwert |
| 920 | `solvis_mia_evaporator_property_index_high_raw` | unsigned Rohwert |
| 921 | `solvis_mia_temperature_threshold_for_standby` | 0,1 °C |
| 922 | `solvis_mia_max_compressor_speed_heating_cooling` | rpm |
| 923 | `solvis_mia_compressor_stop_delay_after_defrost` | s |
| 924 | `solvis_mia_four_way_switching_speed` | rpm |
| 925 | `solvis_mia_four_way_switching_delta_pressure` | 0,01 bar |
| 926 | `solvis_mia_defrost_flow_rate` | 0,1 L/min |
| 927 | `solvis_mia_defrost_slowdown_condensing_temperature` | 0,01 °C |
| 928 | `solvis_mia_defrost_slowdown_speed` | rpm |
| 929 | `solvis_mia_fan_silent_speed_heating_ziehl_abegg` | % |
| 930 | `solvis_mia_fan_speed_1_heating_ziehl_abegg` | % |
| 931 | `solvis_mia_fan_speed_2_slow_heating_ziehl_abegg` | % |
| 932 | `solvis_mia_fan_speed_2_fast_heating_ziehl_abegg` | % |
| 933 | `solvis_mia_fan_silent_speed_heating_weiguang` | % |
| 934 | `solvis_mia_fan_speed_1_heating_weiguang` | % |
| 935 | `solvis_mia_fan_speed_2_slow_heating_weiguang` | % |
| 936 | `solvis_mia_fan_speed_2_fast_heating_weiguang` | % |
| 937 | `solvis_mia_fan_oem` | # |
| 938 | `solvis_mia_fan_silent_speed_cooling_ziehl_abegg` | % |
| 939 | `solvis_mia_fan_speed_1_cooling_ziehl_abegg` | % |
| 940 | `solvis_mia_fan_speed_2_slow_cooling_ziehl_abegg` | % |
| 941 | `solvis_mia_fan_speed_2_fast_cooling_ziehl_abegg` | % |
| 942 | `solvis_mia_fan_silent_speed_cooling_weiguang` | % |
| 943 | `solvis_mia_fan_speed_1_cooling_weiguang` | % |
| 944 | `solvis_mia_fan_speed_2_slow_cooling_weiguang` | % |
| 945 | `solvis_mia_fan_speed_2_fast_cooling_weiguang` | % |
| 947 | `solvis_mia_defrost_relay_lengthening` | min |
| 948 | `heatpump_defrost_flow_source_fixed` | # |
| 957 | `heatpump_regulation_spread_p` | 0,01 |
| 958 | `heatpump_regulation_spread_i` | 0,001 |
| 959 | `heatpump_regulation_spread_d` | 0,01 |
| 960 | `heatpump_regulation_output_p` | 0,01 |
| 961 | `heatpump_regulation_output_i` | 0,001 |
| 962 | `heatpump_regulation_output_d` | 0,01 |
| 963 | `heatpump_regulation_flow_p` | 0,01 |
| 964 | `heatpump_regulation_flow_i` | 0,001 |
| 965 | `heatpump_regulation_flow_d` | 0,01 |
| 966 | `heatpump_expected_power_ramp_slope` | 0,1 kW/min |
| 967 | `heatpump_setpoint_power_ramp_slope_raw` | Rohwert (Format cnv_10_0) |
| 968 | `heatpump_heating_rod_power_ramp_slope_raw` | Rohwert (Format cnv_10_0) |
| 969 | `heatpump_setpoint_flow_ramp_slope_raw` | Rohwert (Format cnv_10_0) |
| 970 | `heatpump_hot_water_target_spread` | K |
| 971 | `heatpump_heating_spread_offset_max` | K |
| 972 | `heatpump_power_setpoint_filter_time` | s |
| 973 | `heatpump_spread_ramp_slope_raw` | Rohwert (Format cnv_10_0) |
| 974 | `heatpump_flow_temperature_sensor_correction` | 0,1 K |
| 975 | `heatpump_return_temperature_sensor_correction` | 0,1 K |
| 976 | `heatpump_heatloop_integration_factor` | W/(K·s) |
| 977 | `heatpump_heatloop_max_power_change_rate` | W/s |
| 1034 | `solid_fuel_boiler_temperature_regulator_p` | 0,01 K |
| 1035 | `solid_fuel_boiler_temperature_regulator_i` | 0,001 |
| 1036 | `solid_fuel_boiler_temperature_regulator_d` | 0,01 |
| 1037 | `solid_fuel_boiler_minimum_temperature` | °C |
| 1038 | `solid_fuel_boiler_hysteresis` | K |
| 1039 | `solid_fuel_boiler_pump_start_delta` | K |
| 1040 | `solid_fuel_boiler_pump_stop_delta` | K |
| 1041 | `lino_or_foreign_boiler_minimum_temperature` | °C |
| 1042 | `lino_or_foreign_boiler_hysteresis` | K |
| 1043 | `lino_or_foreign_boiler_pump_start_delta` | K |
| 1044 | `lino_or_foreign_boiler_pump_stop_delta` | K |
| 33042 | `external_heat_request_analog_input` | mV (Code; Spezifikation nennt 0,1 V) |
| 3633 | `heatpump_heating_rod_modbus_command` | # |

# SC-3 Solarregister als benannte Sensoren

Die folgenden 53 lesbaren Register aus den Solargruppen der SC-3-Datenbank werden ab Version 3.0.0 als Diagnose-Sensoren angeboten. Sie setzen die aktivierte Solarkomponente voraus, werden langsam abgefragt und sind standardmäßig deaktiviert. Die vier beschreibbaren Pumpendrehzahlgrenzen 1542, 1543, 1798 und 1799 bleiben Number-Entitäten. Werte mit fehlerhaften oder fehlenden Quellmetadaten werden ohne erfundene Einheit ausgegeben.

| Adresse | Interner Name | Beschreibung | Einheit / Umrechnung | Hinweis |
| ------: | ------------- | ------------ | -------------------- | ------- |
| 1280 | `solar_switch_value` | Solar-Switch Wert | – | Kodierung in der Quelldatenbank nicht beschrieben |
| 1281 | `solar_collector_max_temp` | Solarkollektor Maximaltemperatur | °C | |
| 1282 | `solar_collector_max_hysteresis` | Solarkollektor Maximaltemperatur Hysterese | K | |
| 1283 | `solar_reference_hysteresis` | Solar Referenztemperatur Hysterese | K | |
| 1284 | `solar_limit_hysteresis` | Solar Begrenzungstemperatur Hysterese | K | |
| 1285 | `solar_tube_start_window_1` | Röhrenkollektor Startzeitfenster 1 | HH:MM | Rohwert Minuten seit Mitternacht |
| 1286 | `solar_tube_stop_window_1` | Röhrenkollektor Endzeitfenster 1 | HH:MM | Rohwert Minuten seit Mitternacht |
| 1287 | `solar_tube_runtime` | Röhrenkollektor Laufzeit | s | |
| 1288 | `solar_tube_start_interval` | Röhrenkollektor Startintervall | min | |
| 1289 | `solar_tube_interval_factor` | Röhrenkollektor Intervallfaktor | – | Rohwert × 0,1 |
| 1290 | `solar_antifreeze_fraction` | Solar Frostschutzmittelanteil | % | |
| 1291 | `solar_heat_meter_pulses_per_liter` | Solar Wärmemengenzähler Impulse pro Liter | Impulse/l | |
| 1292 | `solar_collector_2_shutdown_delta` | Kollektor 2 Abschaltdifferenz | K | |
| 1293 | `solar_collector_2_shutdown_hysteresis` | Kollektor 2 Abschalthysterese | K | |
| 1294 | `solar_surplus_activation_temp` | Solarüberschuss Aktivierungstemperatur | °C | |
| 1295 | `solar_surplus_heating_circuits_mask` | Solarüberschuss Heizkreis-Bitmaske | – | Bit 0 bis 2 |
| 1296 | `solar_tube_start_window_2` | Röhrenkollektor Startzeitfenster 2 | HH:MM | Rohwert Minuten seit Mitternacht |
| 1297 | `solar_tube_stop_window_2` | Röhrenkollektor Endzeitfenster 2 | HH:MM | Rohwert Minuten seit Mitternacht |
| 1298 | `solar_parameter_1298_unidentified` | Solarparameter 1298 (Beschreibung unbekannt) | – | Quelldatenbank enthält anstelle einer Beschreibung eine URL |
| 1299 | `solar_surplus_shutdown_sensor` | Solarüberschuss Abschaltsensor-Auswahl | – | Wertebereich laut Quelldatenbank: 4–5 |
| 1300 | `solar_surplus_shutdown_delta` | Solarüberschuss Abschaltdifferenz | K | |
| 1301 | `solar_delta_t_period` | Solar Delta-T Zeitraum | min | |
| 1302 | `solar_delta_t_sensor_s8_s3` | Solar Delta-T zwischen S8 und S3 | K | |
| 1303 | `solar_reference_max_temp` | Solar Referenztemperatur Maximalwert | °C | |
| 1304 | `solar_limit_temp` | Solar Begrenzungstemperatur | °C | |
| 1305 | `solar_pressure_min` | Solar Mindestdruck | bar | Rohwert × 0,1 |
| 1306 | `solar_pressure_min_calibration_point` | Solar Drucksensor Mindestdruck Kalibrierpunkt | bar | Rohwert × 0,1 |
| 1307 | `solar_pressure_min_voltage` | Solar Drucksensor Mindestdruck Spannung | V | Rohwert × 0,1 |
| 1308 | `solar_pressure_max_calibration_point` | Solar Drucksensor Maximaldruck Kalibrierpunkt | bar | Rohwert × 0,1 |
| 1309 | `solar_pressure_max_voltage` | Solar Drucksensor Maximaldruck Spannung | V | Rohwert × 0,1 |
| 1310 | `solar_tube_post_stagnation_flush` | Röhrenkollektor Spülzeit nach Stillstand | min | |
| 1536 | `solar_secondary_start_delta_t_1` | Solar Sekundärkreis Start-Delta-T 1 | K | Quelle verwendet dieselbe Beschreibung wie bei 1537 |
| 1537 | `solar_secondary_start_delta_t_2` | Solar Sekundärkreis Start-Delta-T 2 | K | Quelle verwendet dieselbe Beschreibung wie bei 1536 |
| 1538 | `solar_secondary_heating_hysteresis` | Solar Sekundärkreis Hysterese Heizbetrieb | K | |
| 1539 | `solar_secondary_hot_water_hysteresis` | Solar Sekundärkreis Hysterese Warmwasserbetrieb | K | |
| 1540 | `solar_secondary_target_delta_t` | Solar Sekundärkreis Delta-T Sollwert | K | |
| 1541 | `solar_secondary_mode` | Solar Sekundärkreis Betriebsart | – | |
| 1544 | `solar_secondary_regulator_p` | Solar Sekundärkreis Regler P | – | Rohwert × 0,01 |
| 1545 | `solar_secondary_regulator_i` | Solar Sekundärkreis Regler I | – | Rohwert × 0,001 |
| 1546 | `solar_secondary_regulator_d` | Solar Sekundärkreis Regler D | – | Rohwert × 0,01 |
| 1547 | `solar_secondary_max_startup_time` | Solar Sekundärkreis Maximale Anlaufzeit | s | |
| 1548 | `solar_secondary_min_shutdown_criteria_time` | Solar Sekundärkreis Mindestzeit Abschaltkriterium | s | |
| 1792 | `solar_primary_start_delta_t_1` | Solar Primärkreis Start-Delta-T 1 | K | Quelle verwendet dieselbe Beschreibung wie bei 1793 |
| 1793 | `solar_primary_start_delta_t_2` | Solar Primärkreis Start-Delta-T 2 | K | Quelle verwendet dieselbe Beschreibung wie bei 1792 |
| 1794 | `solar_primary_min_pump_runtime` | Solar Primärkreis Mindestlaufzeit Pumpe | – | Quelldatenbank nennt als Einheit K, obwohl die Beschreibung eine Laufzeit angibt |
| 1795 | `solar_primary_absolute_temp` | Solar Primärkreis Absoluttemperatur | K | |
| 1796 | `solar_primary_target_delta_t` | Solar Primärkreis Delta-T Sollwert | K | |
| 1797 | `solar_primary_mode` | Solar Primärkreis Betriebsart | – | |
| 1800 | `solar_primary_regulator_p` | Solar Primärkreis Regler P | – | Rohwert × 0,01 |
| 1801 | `solar_primary_regulator_i` | Solar Primärkreis Regler I | – | Rohwert × 0,001 |
| 1802 | `solar_primary_regulator_d` | Solar Primärkreis Regler D | – | Rohwert × 0,01 |
| 1803 | `solar_primary_max_startup_time` | Solar Primärkreis Maximale Anlaufzeit | s | |
| 1804 | `solar_primary_min_shutdown_criteria_time` | Solar Primärkreis Mindestzeit Abschaltkriterium | s | |

# SC-3-Warmwasserregister als benannte Sensoren

Die folgenden 85 lesbaren, bislang nicht als Entitäten umgesetzten Warmwasserregister werden ab Version 3.0.0 als SC3-only-Diagnosesensoren angeboten. Sie werden langsam abgefragt und sind standardmäßig deaktiviert. Die Solltemperatur (2305) und der Nachheizungs-Schalter (2322) sind bereits als steuerbare Entitäten vorhanden. Register 2304 hat laut Quelldatenbank keine bekannten Enum-Werte und wird deshalb als Rohwert ausgegeben. Werte mit widersprüchlichen Einheiten werden unskaliert und ohne Einheit ausgegeben; Quelleneinheiten `1 #` werden als dimensionslose Werte ebenfalls ohne Einheit dargestellt. Zwei Register, die in der Tabellenansicht fälschlich als schreibbar markiert sind, bleiben ausdrücklich lesbare Sensoren.

| Adresse | Interner Name | Beschreibung | Einheit / Umrechnung | Hinweis |
| ------: | ------------- | ------------ | -------------------- | ------- |
| 2304 | `warm_water_mode_raw` | WW Modus / Status | – | Rohwert 0–32767; keine Enum-Zuordnung in der Datenbank |
| 2306 | `warm_water_start_delta` | WW Differenz Einschalten | K | Rohwert × 0,1 |
| 2307 | `warm_water_delta_response_time` | WW Differenz Zeit | s | |
| 2308 | `warm_water_stop_delta` | WW Differenz Abschalten | K | |
| 2309 | `warm_water_min_start_time` | WW minimale Startzeit | s | |
| 2310 | `warm_water_start_limit_delta` | WW Begrenzung Start | K | Rohwert × 0,1 |
| 2311 | `warm_water_pump_smoothing` | WW Pumpenglättung | – | |
| 2312 | `warm_water_min_runtime` | WW Mindestlaufzeit | s | |
| 2313 | `warm_water_buffer_min_temp` | WW Mindesttemperatur Puffer | °C | |
| 2315 | `warm_water_reheat_lockout_time` | WW Nachheizen Sperrzeit | min | |
| 2316 | `warm_water_reheat_min_runtime` | WW Nachheizen Mindestlaufzeit | s | |
| 2317 | `warm_water_reheat_stop_delta` | WW Nachheizen Abschaltdifferenz | K | |
| 2318 | `warm_water_reheat_burner_output` | WW Nachheizen Brennerleistung | % | ParamDB: 10–100 %; Tabelleneinheit und -bereich fehlerhaft, Tabelle meldet Schreibrecht trotz verweigertem Fernschreiben |
| 2319 | `warm_water_buffer_start_delta_burner` | WW-Puffer Startdifferenz Brenner | K | |
| 2320 | `warm_water_buffer_stop_delta_burner` | WW-Puffer Abschaltdifferenz Brenner | K | |
| 2321 | `warm_water_mixing_min_temp` | WW Mindesttemperatur Vermischung | °C | |
| 2323 | `warm_water_flow_min_wss36` | WW-DFG Mindestdurchfluss WWS36 | L/min | Rohwert × 0,1 |
| 2324 | `warm_water_flow_mid_wss36` | WW-DFG mittlerer Durchfluss WWS36 | L/min | Rohwert × 0,1 |
| 2325 | `warm_water_flow_max_wss36` | WW-DFG maximaler Durchfluss WWS36 | L/min | Rohwert × 0,1 |
| 2326 | `warm_water_station_selection` | WW Stationsauswahl | – | Tabellenmaximum 3, ParamDB-Maximum 6 |
| 2327 | `warm_water_regulator_i1_output` | WW-Regler I1 Leistung | – | Quelle: 1 # |
| 2328 | `warm_water_regulator_i1_time` | WW-Regler I1 Zeit | – | REGEL_I1_ZEIT, Quelle: 1 #; nicht „Nachheizungsstart“ |
| 2329 | `warm_water_regulator_i1_correction_limit` | WW-Regler I1 Korrekturbegrenzung | – | Quelle: 1 # |
| 2330 | `warm_water_regulator_i2` | WW-Regler I2 | – | Rohwert × 0,1 |
| 2331 | `warm_water_regulator_i2_output` | WW-Regler I2 Leistung | – | Quelle: 1 # |
| 2332 | `warm_water_regulator_i2_time` | WW-Regler I2 Zeit | – | Quelle: 1 # |
| 2333 | `warm_water_regulator_i2_correction_limit` | WW-Regler I2 Korrekturbegrenzung | – | Quelle: 1 # |
| 2334 | `warm_water_regulator_i3` | WW-Regler I3 | – | Rohwert × 0,1 |
| 2335 | `warm_water_regulator_i3_output` | WW-Regler I3 Leistung | – | Quelle: 1 # |
| 2336 | `warm_water_regulator_i3_time` | WW-Regler I3 Zeit | – | Quelle: 1 # |
| 2337 | `warm_water_regulator_i3_correction_limit` | WW-Regler I3 Korrekturbegrenzung | – | Quelle: 1 # |
| 2338 | `warm_water_regulator_start_damping` | WW-Regler Startdämpfung | – | Quelle: 1 # |
| 2339 | `warm_water_regulator_d` | WW-Regler D-Anteil | – | Quelle: 1 # |
| 2340 | `warm_water_regulator_d_time` | WW-Regler D-Zeit | – | Quelle: 1 # |
| 2341 | `warm_water_regulator_d_influence` | WW-Regler D-Eingriff | – | Quelle: 1 # |
| 2342 | `warm_water_regulator_d_correction_duration` | WW-Regler D-Korrekturdauer | – | Quelle: 1 # |
| 2343 | `warm_water_regulator_d_i_correction_flow_increase` | WW-Regler D/I-Korrektur bei Durchflusserhöhung | – | Quelle: 1 # |
| 2344 | `warm_water_regulator_d_i_correction_flow_decrease` | WW-Regler D/I-Korrektur bei Durchflussabsenkung | – | Quelle: 1 # |
| 2345 | `warm_water_regulator_d_correction_negative` | WW-Regler D-Korrektur negativ | – | Quelle: 1 # |
| 2346 | `warm_water_regulator_d_correction_positive` | WW-Regler D-Korrektur positiv | – | Quelle: 1 # |
| 2347 | `warm_water_regulator_negative_intervention_delta` | WW-Regler negative Eingriffsgrenze | K | Rohwert × 0,1 |
| 2348 | `warm_water_regulator_negative_d_correction_limit` | WW-Regler negative D-Korrekturgrenze | % | |
| 2349 | `warm_water_regulator_positive_intervention_delta` | WW-Regler positive Eingriffsgrenze | K | Rohwert × 0,1 |
| 2350 | `warm_water_regulator_positive_d_correction_limit` | WW-Regler positive D-Korrekturgrenze | % | |
| 2351 | `warm_water_regulator_gain` | WW-Regler Gesamtverstärkung | % | |
| 2352 | `warm_water_regulator_p` | WW-Regler P-Anteil | – | Rohwert × 0,1 |
| 2353 | `warm_water_regulator_p_dynamic` | WW-Regler P-Dynamik | % | |
| 2354 | `warm_water_regulator_p_time` | WW-Regler P-Zeit | s | Rohwert × 0,5 |
| 2355 | `warm_water_regulator_i` | WW-Regler I-Anteil | – | Rohwert × 0,1 |
| 2356 | `warm_water_regulator_i_time` | WW-Regler I-Zeit | s | Rohwert × 0,5 |
| 2357 | `warm_water_regulator_d_flow_correction_limit` | WW-Regler D-Korrektur / Durchflussregler | – | Quelle: 1 #; Bezeichnung in Quelldatenbank und ParamDB weicht ab |
| 2358 | `warm_water_regulator_i_correction_max` | WW-Regler I-Korrektur Maximum | – | Quelle: 1 #; Bezeichnung in Quelldatenbank und ParamDB weicht ab |
| 2359 | `warm_water_output_min_wss24` | WW-DFG Mindestleistung WWS24 | % | Rohwert × 0,25 |
| 2360 | `warm_water_flow_min_wss24` | WW-DFG Mindestdurchfluss WWS24 | L/min | Rohwert × 0,1 |
| 2361 | `warm_water_output_mid_wss24` | WW-DFG mittlere Leistung WWS24 | % | Rohwert × 0,25 |
| 2362 | `warm_water_flow_mid_wss24` | WW-DFG mittlerer Durchfluss WWS24 | L/min | Rohwert × 0,1 |
| 2363 | `warm_water_output_max_wss24` | WW-DFG maximale Leistung WWS24 | % | Rohwert × 0,25 |
| 2364 | `warm_water_flow_max_wss24` | WW-DFG maximaler Durchfluss WWS24 | L/min | Rohwert × 0,1 |
| 2365 | `warm_water_flow_regulator_i_dynamic_1` | WW-DFG I-Dynamik 1 | % | |
| 2366 | `warm_water_flow_regulator_i_dynamic_2` | WW-DFG I-Dynamik 2 | % | |
| 2367 | `warm_water_flow_regulator_i_max_adjustment` | WW-DFG I-Maximalanpassung | – | Quelle: 1 # |
| 2368 | `warm_water_flow_regulator_curve_correction_disabled` | WW-DFG Kennlinienkorrektur deaktiviert | – | Wertebereich 0–1 |
| 2369 | `warm_water_flow_regulator_5k_correction` | WW-DFG Korrektur bei 5 K | K | Rohwert × 0,1 |
| 2370 | `warm_water_flow_regulator_postrun` | WW-DFG Nachlaufzeit | s | Rohwert × 0,5 |
| 2371 | `warm_water_pulses_per_liter` | WW-DFG Impulse pro Liter | Impulse/l | |
| 2372 | `warm_water_flow_regulator_shutdown_temp` | WW-DFG Abschalttemperatur Regler | °C | |
| 2373 | `warm_water_flow_regulator_gain` | WW-DFG Reglerverstärkung | % | |
| 2374 | `warm_water_flow_regulator_i_dynamic_reduction` | WW-DFG dynamische Reduzierung I-Anteil | % | |
| 2375 | `warm_water_flow_regulator_d_increase` | WW-DFG D-Anteil Durchflusserhöhung | – | Rohwert × 0,1; Quelleneinheit unklar |
| 2376 | `warm_water_flow_regulator_d_decrease` | WW-DFG D-Anteil Durchflussabsenkung | – | Rohwert × 0,1; Quelleneinheit unklar |
| 2377 | `warm_water_flow_regulator_d_time` | WW-DFG D-Anteil Zeit | s | Rohwert × 0,5 |
| 2378 | `warm_water_flow_curve_wss24` | WW-DFG Kennlinie 0,5 l/min WWS24 | % | Rohwert × 0,5 |
| 2379 | `warm_water_flow_curve_wss36` | WW-DFG Kennlinie 0,5 l/min WWS36 | % | Rohwert × 0,5 |
| 2380 | `warm_water_output_min_wss36` | WW-DFG Mindestleistung WWS36 | % | Rohwert × 0,25 |
| 2381 | `warm_water_output_mid_wss36` | WW-DFG mittlere Leistung WWS36 | % | Rohwert × 0,25 |
| 2382 | `warm_water_output_max_wss36` | WW-DFG maximale Leistung WWS36 | % | Rohwert × 0,25 |
| 2383 | `warm_water_lino3_setpoint_mode` | WW Sollwertmodus Lino3 | – | Wertebereich 0–1 |
| 2384 | `warm_water_cycling_limit` | WW Taktgrenze | % | |
| 2385 | `warm_water_shutoff_time_raw` | WW Abschaltzeit | – | Unskalierter Rohwert; Beschreibung nennt 0,25 s-Schritte, ParamDB-Einheit dagegen 1 s |
| 2386 | `warm_water_cycle_time_raw` | WW Taktzeit | – | Unskalierter Rohwert; Beschreibung nennt 0,25 s-Schritte, ParamDB-Einheit dagegen 1 s |
| 2387 | `warm_water_comfort_reheat_zone_3_over_s4` | WW Komfortnachheizung ZF3 über S4 | – | Nur lesbar; Tabellenangabe zum Schreibrecht wird laut ParamDB mit „Illegal Function“ abgelehnt |
| 2388 | `warm_water_reheat_frost_protection_start_temp` | WW Nachheizen Frostschutz Starttemperatur | °C | |
| 2389 | `warm_water_mia_meter_pulses_per_liter` | Impulsrate Mia-VSG-Platine | Impulse/l | |
| 2390 | `warm_water_reheat_heatpump_output_percent` | WW Nachheizen Wärmepumpenleistung prozentual | % | |
| 2391 | `warm_water_reheat_heatpump_output_absolute` | WW Nachheizen Wärmepumpenleistung absolut | kW | Rohwert × 0,1 |

# SC-3-HKR-Register als benannte Entitäten

Die folgenden 81 bisher generischen HKR1–3-Rohregister werden ab Version 3.0.0 als deaktivierte Diagnose-Entitäten mit langsamer Abfrage angeboten. Messwerte und Konfigurationswerte erhalten Einheiten und passende Home-Assistant-Geräteklassen; drei 0/1-Abschaltparameter je Kreis sind Binärsensoren. Die Urlaubsparameter sind beschreibbar und als Number-Entitäten in der Holding-Register-Tabelle oben dokumentiert. Die HKR-Statusregister 2816/3072/3328 bleiben ausdrücklich unskalierte Rohwerte, weil ihre Bedeutung nicht belegt ist. Register 2860/3116/3372 (Mischer-Startphase) sind in der ParamDB ergänzt, obwohl sie in der Rohtabelle fehlen.

| Offset | HKR1 Adresse / Entität | HKR2 Adresse / Entität | HKR3 Adresse / Entität | Beschreibung | Einheit / Umrechnung | Hinweis |
| -----: | ---------------------- | ---------------------- | ---------------------- | ------------ | -------------------- | ------- |
| 0 | 2816 · `hkr1_status_raw` | 3072 · `hkr2_status_raw` | 3328 · `hkr3_status_raw` | Heizkreis Status | – | Rohwert 0–32767; Bedeutung unbekannt |
| 11 | 2827 · `hkr1_room_influence` | 3083 · `hkr2_room_influence` | 3339 · `hkr3_room_influence` | Raumeinfluss | % | |
| 12 | 2828 · `hkr1_start_overshoot` | 3084 · `hkr2_start_overshoot` | 3340 · `hkr3_start_overshoot` | Einschaltüberhöhung | % | |
| 13 | 2829 · `hkr1_preheat_time` | 3085 · `hkr2_preheat_time` | 3341 · `hkr3_preheat_time` | Vorhaltezeit | min | |
| 14 | 2830 · `hkr1_flow_temp_max` | 3086 · `hkr2_flow_temp_max` | 3342 · `hkr3_flow_temp_max` | Maximale Vorlauftemperatur | °C | |
| 15 | 2831 · `hkr1_flow_temp_min` | 3087 · `hkr2_flow_temp_min` | 3343 · `hkr3_flow_temp_min` | Minimale Vorlauftemperatur | °C | |
| 16 | 2832 · `hkr1_offset` | 3088 · `hkr2_offset` | 3344 · `hkr3_offset` | Vorlauf-Offset | K | Kein Heizkurven-Steigungswert |
| 17 | 2833 · `hkr1_offset_correction` | 3089 · `hkr2_offset_correction` | 3345 · `hkr3_offset_correction` | Vorlauf-Offsetkorrektur | K | |
| 18 | 2834 · `hkr1_averaging_period` | 3090 · `hkr2_averaging_period` | 3346 · `hkr3_averaging_period` | Außentemperatur-Mittelwertzeitraum | min | |
| 19 | 2835 · `hkr1_room_temp_shutoff_enabled` | 3091 · `hkr2_room_temp_shutoff_enabled` | 3347 · `hkr3_room_temp_shutoff_enabled` | Raumtemperatur-Abschaltung aktiviert | Binärsensor | Nur lesbar; 0/1 |
| 20 | 2836 · `hkr1_room_temp_shutoff_hysteresis` | 3092 · `hkr2_room_temp_shutoff_hysteresis` | 3348 · `hkr3_room_temp_shutoff_hysteresis` | Raumtemperatur-Abschalthysterese | K | |
| 21 | 2837 · `hkr1_outdoor_temp_max_shutoff_enabled` | 3093 · `hkr2_outdoor_temp_max_shutoff_enabled` | 3349 · `hkr3_outdoor_temp_max_shutoff_enabled` | Abschaltung bei maximaler Außentemperatur aktiviert | Binärsensor | Nur lesbar; 0/1 |
| 22 | 2838 · `hkr1_outdoor_temp_max` | 3094 · `hkr2_outdoor_temp_max` | 3350 · `hkr3_outdoor_temp_max` | Maximale Außentemperatur-Abschaltgrenze | °C | |
| 23 | 2839 · `hkr1_outdoor_temp_max_shutoff_hysteresis` | 3095 · `hkr2_outdoor_temp_max_shutoff_hysteresis` | 3351 · `hkr3_outdoor_temp_max_shutoff_hysteresis` | Hysterese obere Außentemperatur-Abschaltgrenze | K | |
| 24 | 2840 · `hkr1_outdoor_temp_min_shutoff_enabled` | 3096 · `hkr2_outdoor_temp_min_shutoff_enabled` | 3352 · `hkr3_outdoor_temp_min_shutoff_enabled` | Abschaltung bei minimaler Außentemperatur aktiviert | Binärsensor | Nur lesbar; 0/1 |
| 25 | 2841 · `hkr1_outdoor_temp_min` | 3097 · `hkr2_outdoor_temp_min` | 3353 · `hkr3_outdoor_temp_min` | Minimale Außentemperatur-Abschaltgrenze | °C | |
| 26 | 2842 · `hkr1_outdoor_temp_min_shutoff_hysteresis` | 3098 · `hkr2_outdoor_temp_min_shutoff_hysteresis` | 3354 · `hkr3_outdoor_temp_min_shutoff_hysteresis` | Hysterese untere Außentemperatur-Abschaltgrenze | K | |
| 27 | 2843 · `hkr1_frost_outdoor_temp` | 3099 · `hkr2_frost_outdoor_temp` | 3355 · `hkr3_frost_outdoor_temp` | Frostschutz-Außentemperatur | °C | |
| 28 | 2844 · `hkr1_frost_room_temp` | 3100 · `hkr2_frost_room_temp` | 3356 · `hkr3_frost_room_temp` | Frostschutz-Raumtemperatur | °C | |
| 29 | 2845 · `hkr1_mixer_total_runtime` | 3101 · `hkr2_mixer_total_runtime` | 3357 · `hkr3_mixer_total_runtime` | Mischer-Gesamtlaufzeit | s | ParamDB-Bereich und -Einheit |
| 30 | 2846 · `hkr1_mixer_cycle_time` | 3102 · `hkr2_mixer_cycle_time` | 3358 · `hkr3_mixer_cycle_time` | Mischer-Taktzeit | s | |
| 31 | 2847 · `hkr1_mixer_runtime_factor` | 3103 · `hkr2_mixer_runtime_factor` | 3359 · `hkr3_mixer_runtime_factor` | Mischer-Laufzeitfaktor | s/K | Rohwert × 0,1 |
| 32 | 2848 · `hkr1_day_temp_time_limit` | 3104 · `hkr2_day_temp_time_limit` | 3360 · `hkr3_day_temp_time_limit` | Tagbetrieb Temperatur-Zeitlimit | °C | |
| 33 | 2849 · `hkr1_day_duration_time_limit` | 3105 · `hkr2_day_duration_time_limit` | 3361 · `hkr3_day_duration_time_limit` | Tagbetrieb Zeitlimitdauer | h | |
| 34 | 2850 · `hkr1_setback_temp_time_limit` | 3106 · `hkr2_setback_temp_time_limit` | 3362 · `hkr3_setback_temp_time_limit` | Absenkbetrieb Temperatur-Zeitlimit | °C | |
| 35 | 2851 · `hkr1_setback_duration_time_limit` | 3107 · `hkr2_setback_duration_time_limit` | 3363 · `hkr3_setback_duration_time_limit` | Absenkbetrieb Zeitlimitdauer | h | |
| 44 | 2860 · `hkr1_mixer_start_phase` | 3116 · `hkr2_mixer_start_phase` | 3372 · `hkr3_mixer_start_phase` | Mischer-Startphase | s | ParamDB-Eintrag, fehlt in der Rohtabelle |
