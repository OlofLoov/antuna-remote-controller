# Sammanfattning

Jag ville se vad som går att göra med dagens AI-verktyg, och valde ett
enkelt projekt att testa på: en fjärrkontroll med riktiga knappar till
min Apple TV. Tjugofem dagar efter första commit parade mitt eget
kretskort med Apple TV:n och fungerade på första försöket.

Själva prylen är inte poängen. Poängen är hur lite jag gjorde själv.

Jag har inte ritat ett schema, dragit en ledare, modellerat ett skal
eller skrivit en rad firmware. Jag skrev prompter till Claude Code, tog
besluten, skrev ut delarna och höll programmeringskabeln mot kortet.
Det jag bidrog med var vanliga arbetssätt från branschen:

- **Krav först.** Varje del börjar som en specifikation med beslut och
  en uppgiftslista (OpenSpec).
- **Bevisa innan du bygger.** Bluetooth-länken provades på ett
  utvecklingskort innan kretskortet beställdes.
- **Allt som kod.** Kretskortet (KiCad via skript, Freerouting), skalet
  (build123d) och firmwaren (Zephyr på en nRF54L10) ligger i samma
  repo.
- **Automatiska kontroller.** Elregler, designregler och passform körs
  vid varje push. Bygget stoppar om kortet inte får plats i skalet.
- **Iterera på prototyper.** Skalet skrevs ut, provades och ändrades
  flera gånger.

Kortet tillverkades och monterades av JLCPCB. Skalet skrevs ut hemma.

Kvar att göra: viloläge, så att två AAA-batterier räcker i månader och
inte dagar, och knapparna.

github.com/OlofLoov/antuna-remote-controller
