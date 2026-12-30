## 30/12/2026 (2) — ventilador: el panel puede llegar a parado (min_pwm=0, BSP 85)

- Pregunta de Fransis: la curva nunca llega a parado / no hay modo parado? Hardware: si (`pwm-fan` cooling-levels <0 ...>; `pwm1=0` con enable=1 para el ventilador). Nuestro `pocknix-fancontrol` (masked, cede al Panel) SI llega a 0 (SPEEDS ... 51 0; modo `off`).
- El que no bajaba era el **Panel de Control (Hooandee)**: su backend `pocknix-pwm` (PocknixFanBackend -> ArmadaFanBackend -> GenericPwmFanBackend min_duty=powerd_min_duty()) lee `[fan] min_pwm` de `/etc/armada/power-profiles.conf`; sin fichero cae a `_DEFAULT_MIN_DUTY = 51` -> pwm clavado en 51 aunque el preset `silent` diga 0 a 40C.
- **Arreglo**: BSP 85 instala `/etc/armada/power-profiles.conf` con `[fan] min_pwm = 0` (backup). En la Portal: reiniciado `pocknix-decky-loader.service`, Panel loguea `Fan transition pocknix-pwm curve applied`, `pwm1 = 0` a ~37C con preset `silent`. Publicado en R2 sm8750 (+1 -1).

