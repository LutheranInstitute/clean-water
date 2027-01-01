# SEDE NLL · EL BORDO
## Infraestructura comunitaria resiliente | Especificación funcional v0.1
**Zacapa, Guatemala · 1 de enero de 2027 · Anteproyecto privado · HOLD para operación**

**Propósito:** nutrir vidas mediante agua segura, conservación de alimentos, energía confiable y formación de miembros capaces de construir sus propias soluciones. Un centro demostrativo, de servicio y de investigación aplicada, no una planta ya certificada.

**Principio:** evidencia ≠ autoridad. Un modelo, sensor, firma o recibo no certifica inocuidad ni autoriza operación. El responsable humano y el profesional competente deciden dentro del marco aplicable.

### 01 · Inventario y alcance

| Elemento | Estado informado por el principal |
|---|---|
| Cisterna | Existe; capacidad, condición sanitaria y procedencia del agua pendientes |
| Tanque de agua | En instalación; capacidad y ubicación pendientes |
| Bomba hidroneumática | Existe; placa, curva, presión, arranque y estado pendientes |
| Filtración / potabilización | No instalada |
| Electricidad | Interrupciones de abastecimiento reportadas; historial no medido |
| Refrigeración / congelación | Necesidad planteada; equipos y capacidades no confirmados |
| Sede y servicios | El Bordo, Zacapa; levantamiento de inmueble y dotación pendientes |

**No asumir**: dimensiones, distribución física, predio, caudal, calidad de agua, potencia, tarifas, número real de miembros, licencias ni instalaciones disponibles fuera de lo informado. Todas las metas siguientes son propuestas de diseño, no datos de campo.

### 02 · Programa físico y separación funcional

- Acceso de miembros: mostrador, entrega/recepción, registro y aula; flujo accesible, sin ingreso libre a zonas técnicas.
- Agua cruda: captación/suministro, cisterna, bombeo y tratamiento elegido por especialista según análisis.
- Agua tratada: almacenamiento protegido, zona limpia de llenado y cierre, punto de muestreo, lote y despacho. Separación de agua cruda y potable; control de conexiones cruzadas.
- Envases retornables: recepción e inspección de envases usados, lavado/sanitización validada, almacenamiento limpio y circulación unidireccional hacia llenado. Rechazo de envases deteriorados o de procedencia inadecuada.
- Alimentación: recepción, almacenamiento seco, refrigeración y congelación, separación entre crudos y preparados, superficies lavables y zona de preparación si se autoriza. La cocina o comedor, si se incorpora, es un proyecto sanitario adicional.
- Energía: tablero y cargas críticas, baterías/inversor en local protegido conforme a diseño competente, generación solar donde sea viable, generador de emergencia exterior si se selecciona.
- Laboratorio R&D y aula: banco de prototipos sin conexión al agua de consumo ni a alimentos de distribución; cómputo local, instrumentos, biblioteca, formación y mantenimiento.
- Seguridad e higiene: sanitarios y lavado de manos, residuos/drenajes, ventilación, rutas de evacuación, accesibilidad, protección eléctrica e incendios. Plano y requisitos aplicables por técnico local; no se fijan dimensiones sin levantamiento.

Flujos conceptuales; no plano constructivo: retorno de envases → zona sucia → lavado validado → zona limpia → llenado cerrado → distribución. Alimentos y prototipos tienen circuitos separados.

### 03 · OSW://clean-water — agua y envases

**W-01** Evaluación de fuente, cisterna, tanque, redes y demanda. Inspección sanitaria, análisis de laboratorio competente del agua de entrada y de salida. Definir riesgos microbiológicos, químicos y físicos según la fuente.

**W-02** Selección y validación de múltiples barreras apropiadas al riesgo: tratamiento, almacenamiento, distribución, limpieza de envases y vigilancia. No imponer una tecnología antes de los resultados. Los cálculos AguaClara Gate A0 son investigación reproducible, no validación de una planta.

**W-03** Prevención de recontaminación. Materiales aptos para contacto con agua potable, envases diseñados para reutilización, tapones/cierres compatibles, procedimiento de sanitización validado, registros de lote y trazabilidad. Vidrio retornable preferente donde sea práctico y seguro; garrafón reutilizable de 18.9 L y galón de 3.8 L como formatos propuestos.

**W-04** Meta comercial de estudio: 200 familias × 8 recargas/mes × 18.9 L = 30,240 L/mes. En 26 días de atención: promedio 62 garrafones o 1,163 L/día vendidos. No es caudal nominal de equipo: añadir pérdidas, lavado, rechazo, demanda interna, picos y contingencias según medición.

**W-05** Liberación de lotes por responsable designado según plan de seguridad, resultados válidos y permisos aplicables. Ante resultado adverso, dato vencido o incertidumbre relevante: inmovilizar lotes afectados, investigar y activar protocolo aprobado de aviso/retiro. Nunca confiar solo en transparencia, pH o sensores.

### 04 · OSW://cold-chain — alimentación

**F-01** Dimensionar refrigerador, congelador, almacenamiento seco e inventario según kg por categoría, volumen, frecuencia de suministro y destino (programa alimentario, distribución o preparación). No se presume capacidad.

**F-02** Referencia educativa OMS: refrigerar perecederos prontamente, preferentemente por debajo de 5 °C. Límites, duración, descongelación y reglas de descarte por producto deben figurar en protocolo validado; refrigeración no vuelve seguro un alimento contaminado.

**F-03** Registrar temperatura por equipo mediante instrumentos calibrados, identificación de lote, recepción, fecha de vencimiento, incidencias, limpieza y rotación según vencimiento. Alarmas por desviación y por datos ausentes. Mantener separados crudos y preparados, proteger del contacto cruzado.

**F-04** Ensayar con equipo vacío o carga simulada no alimentaria: siete días de registro de temperatura y energía bajo condiciones representativas, incluidos ciclos normales de apertura y prueba supervisada de pérdida de energía. La prueba se acepta únicamente contra requerimientos aprobados del producto y equipo; no se proyecta seguridad a alimentos reales a partir de un ensayo vacío.

**F-05** Procedimiento ante apagón, fallo de sensor o desviación: proteger frío, registrar tiempo y temperatura disponibles, aislar los alimentos afectados y decidir su disposición según responsable capacitado y protocolo aplicable. Sin venta o distribución de alimentos con estado incierto.

### 05 · OSW://energy — resiliencia eléctrica

**E-01** Inventario por circuito: tensión/fases, potencia nominal, potencia de arranque, kWh/día, simultaneidad y criticidad. Técnico eléctrico verifica placa y protecciones de bomba y compresores. Registrar duración/frecuencia de apagones y condiciones térmicas del sitio; siete días iniciales de medición, ampliar si no es representativo.

**E-02** Prioridades: frío y controles/monitoreo esenciales; bombeo y tratamiento según requisitos sanitarios y picos; servicios no críticos pueden suspenderse. No se retoma tratamiento tras interrupción sin verificar condiciones del proceso.

**E-03** Arquitectura a evaluar: red + solar + baterías/inversor con capacidad de respaldo aislado + generador de emergencia si se justifica. UPS independiente para registros y comunicaciones según cargas. Solar por sí sola no garantiza respaldo durante una falla de red.

**E-04** Energía de respaldo: E útil (kWh) = carga media (kW) × horas. Ejemplo exclusivamente ilustrativo: 0.5 kW × 12 h = 6 kWh entregados a la carga. Batería nominal, potencia del inversor, autonomía real, arranque, pérdidas, reserva, temperatura, generación y recarga requieren mediciones y cálculo profesional.

**E-05** Transferencia y protecciones por electricista calificado, sin retroalimentar red durante falla. Si hay generador, ubicación exterior segura lejos de aberturas, control de CO/incendio y combustible aprobado. Aceptación: prueba supervisada de cambio de fuente, cargas críticas, recuperación, alarmas y registros; no intervención en tableros por estudiantes.

### 06 · 📟 NLLac — aula y operación digital

- Aula OSW: inscripción → copia o fork de material con licencia y créditos → aprendizaje → práctica con datos ficticios → enseñanza. Repositorios publicados solo después de autorización y revisión de datos. clean-water existe como investigación privada; cold-chain y energy son propuestas.
- Credencial virtual de miembro: acceso al registro y beneficios una vez verificada afiliación según reglas de la asociación. Inscripción al aula no equivale automáticamente a afiliación, consentimiento ni permiso de pago.
- Recepción de envase → validación → pedido → autorización de pago → entrega de lote liberado → recibo. Depósito retornable separado de ingreso por agua. QR del lote sin datos personales.
- Datos privados: identificación de miembro, depósitos, compras y permisos, con acceso mínimo, copias protegidas, registro de eventos y rectificación. No credenciales ni historias personales en repositorios públicos.
- Datos públicos posibles: método, esquemas, código, resultados agregados no identificables, manuales y evidencia con licencia y atribución. .llm inteligencia transportable; .æ intención y restricciones; la autoridad no se bifurca.
- Software offline-first: registro local, sincronización cuando vuelva la conexión; no duplicar transacciones. Fallas de red no deben permitir liberar producto incierto. Control físico crítico separado de agentes y prototipos.
- R&D: cálculos, CAD, simulaciones, sensores y prácticas reproducibles en un entorno aislado. Los resultados de laboratorio no equivalen a autorización sanitaria.

### 07 · Viabilidad económica del agua (escenario, no presupuesto)

Precios anunciados de referencia en Zacapa: Jireh Q5 por llenado (22/10/2026); Aqua Finner Q8 garrafón retornable; Salvavidas Q19 líquido y Q79 con envase en catálogo. Consultar precios vigentes directamente antes de fijar tarifa. Modelo: ingreso neto Q8 por recarga, costo variable hipotético Q2/recarga, Q7,000 costos fijos mensuales hipotéticos (incluye trabajo remunerado, control de calidad y mantenimiento). No supone gratuidad del trabajo.

| Familias | Recargas/mes | Ingresos/mes | Excedente operativo estimado |
|---:|---:|---:|---:|
| 100 | 800 | Q6,400 | -Q2,200 |
| 200 | 1,600 | Q12,800 | Q2,600 |
| 300 | 2,400 | Q19,200 | Q7,400 |

Equilibrio: 7,000/(8-2) = 1,166.67; 1,167 recargas, o 146 familias a 8 recargas por mes. A 200 familias el excedente hipotético es Q31,200/año antes de impuestos, recuperación de capital, reinversión y estacionalidad. Q5 de ingreso neto por recarga con los mismos costos produciría una pérdida mensual de Q2,200 a 200 familias.

No sumar depósitos a ventas. Separar costos por línea y reservar mantenimiento/contingencias antes de destinar excedentes a R&D. No se supone precio o demanda para vidrio, alimentos o energía. Cotizar CAPEX, OPEX, personal/beneficios, tratamiento, análisis, consumibles, lavado, envases, transporte, electricidad, permisos, seguros y reposición. Antes de operar, confirmar con asesor local la forma jurídica, estatutos, contabilidad, impuestos, destino legítimo del excedente y permisos. No distribuir utilidades privadas de fondos destinados a la misión.

### 08 · Puertas de aceptación y primeras tareas

| Puerta | Evidencia exigida para avanzar |
|---|---|
| G0 · Levantamiento | Plano y fotos autorizadas de sede, inventario, fuente/caudal, análisis de agua, demanda, historial eléctrico, uso alimentario |
| G1 · Anteproyecto | Diseño sanitario e hidráulico; flujo limpio/sucio; carga/arranque y diseño eléctrico; frío y seguridad; revisión profesional; cotizaciones y presupuesto |
| G2 · Piloto aislado | Pruebas con agua no destinada a consumo y carga alimentaria simulada; sensores/calibración, energía, incidencias, bitácora; sin público |
| G3 · Puesta en servicio | Validación integral por especialistas; resultados de laboratorio y plan de muestreo, procedimientos, personal formado, permisos/registro aplicables; aceptación del responsable |
| G4 · Operación limitada | Lotes trazables, devoluciones, alertas, recibos de miembros, autorización por acción, costos reales y vigilancia continua |
| G5 · Replicación | Documentación de fuentes/licencias, datos anonimizados, resultados reproducibles, revisión técnica y permiso de publicación; cada sede valida su instalación |

**Estado actual:** G0 parcial, inventario únicamente informado; G1–G5 HOLD. No diseño listo para construcción, ni compra, ni autorización para producir o vender agua/alimentos.

**Primer encargo de campo:** levantar ubicación de cisterna/tanque/bomba y foto de placas, dimensiones y estado sanitario; identificar fuente e historial; registrar plan de muestreo con especialista, recibo de electricidad y apagones; inventariar espacio disponible, ventilación, drenajes y necesidades de frío; estimar familias por encuesta voluntaria y consumo; obtener cotizaciones únicamente cuando se conozca el alcance. Usar registro privado sin datos de menores.

### Referencias y trazabilidad (consultadas 2027-01-01)

- OMS, Guidelines for drinking-water quality: small water supplies (2024): https://www.who.int/publications/i/item/9789240088740
- OMS, Sanitary inspection: filling station and water cart (2026): https://www.who.int/publications/m/item/sanitary-inspection-package-%28drinking-water%29--filling-station-and-water-cart
- FAO/OMS Codex, CXC 48-2001 (higiene de agua envasada) y CXS 227-2001 (agua envasada no mineral): https://www.fao.org/fao-who-codexalimentarius/codex-texts/all-standards/en/
- Código de Salud Guatemala, Decreto 90-97, arts. 87, 130, 140 (confirmar requisitos particulares con MSPAS): https://cdv.mspas.gob.gt/dataset/2129db9d-1b22-4fe7-93ab-107eae0b44f9/resource/acb6ee4c-0cf1-4a96-9438-378e4b0207d9/download/codigo-de-salud-guatemala-decreto-90-97.pdf
- CDC, Safe water storage: https://www.cdc.gov/global-water-sanitation-hygiene/about/about-safe-water-storage.html
- OMS, Five keys to safer food: https://www.who.int/activities/promoting-safe-food-handling/five-key-to-safer-food/
- FAO, Cold chains: https://www.fao.org/energy/areas-of-work/cross-cutting-areas/cold-chains/en
- FoodSafety.gov, Food safety during power outage: https://www.foodsafety.gov/food-safety-charts/food-safety-during-power-outage
- DOE, Solar and resilience basics: https://www.energy.gov/cmei/systems/solar-and-resilience-basics
- CPSC, Generator safety: https://www.cpsc.gov/Safety-Education/Safety-Guides/Carbon-Monoxide-Home/Generators-and-Engine-Driven-Tools
- Referencias de mercado: [Jireh](https://www.businesses10.com/GT/Zacapa/505936192612443/Purificadora-JIREH-Zacapa), [Aqua Finner](https://www.foodbevg.com/GT/Guatemala-City/928188137047787/Aqua-Finner), [Salvavidas Zacapa](https://salvavidasenlinea.com.gt/location/zacapa/).
- AguaClara: https://github.com/AguaClara-Reach/aguaclara ; revisión estudiada 9bfaaa4e33550382e060ff0e467d9794faea76c8. Gate A0 interno: 360/360 comprobaciones de investigación y 131/131 de auditoría, no validación física.
- Base de alcance: conversación con M. Yael Méndez (1 de enero de 2027). Licencia de documentos propios: CC BY 4.0 (código y scripts: MIT), aprobada por Yael en el chat el 2027-01-01 13:54 CST («Todo»); publicación más allá de la visibilidad del repositorio, pendiente; no se reproducen documentos de terceros.

**Responsabilidad:** especificación funcional preliminar para revisión del principal y profesionales guatemaltecos. No sustituye diseño, inspección, permisos ni certificación. No se ha instalado, comprado, vendido o contactado a terceros.
