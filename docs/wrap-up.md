# Wrap-up

![Kapslingens bakstycke med knapparna, kretskortet och framstycket](wrap-up.jpg)

Runt 20 dagar från idé till fungerande produkt i handen.

Mitt senaste kompetensutvecklingsprojekt har varit att utforska hur en
process för produktutveckling kan se ut när AI gör en stor del av
jobbet. Valet föll på att bygga en egen fjärrkontroll till Apple TV.

AI användes genom hela kedjan, från design av kretskort och kapsling
till firmware.

Några principer som tillämpades längs vägen:

* Specs first. Spec Driven Development med OpenSpec.
* Everything as code. PCB (KiCad/Freerouting), kapsling (build123d) och
  firmware (Zephyr/nRF54L10) i samma repo.
* Automated checks. ERC, DRC och fit checks vid varje push.
* Prototype early. Firmware testades på ett dev kit innan kretskortet
  beställdes från JLCPCB, som även stod för komponentmonteringen.
  Kapslingen 3D-printades och itererades flera gånger.

Tröskeln för att ta sig an ett nytt teknikområde har blivit betydligt
lägre. Det innebär inte nödvändigtvis att en maskiningenjör blir
utvecklare eller tvärtom. Men med AI som verktyg kan man ta sig längre
utanför sitt eget kompetensområde än tidigare.

Nästa utvecklingsprojekt blir att tillämpa samma arbetssätt på något
betydligt mer avancerat.
