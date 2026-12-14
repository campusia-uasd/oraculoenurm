/* ══ Datos: el banco oficial (data/enurm.json, lo genera la GitHub Action) o, si aún no existe, un DEMO marcado como ficticio ══ */
const AREAS = [["basicas", "Ciencias básicas"], ["pedia", "Pediatría"], ["gineobs", "Obstetricia y Ginecología"], ["mi", "Medicina interna"], ["cirugia", "Cirugía general y afines"]].map(([id, nombre]) => ({id, nombre}));
const ASIGS_BASE = [["anatomia", "Anatomía", "basicas"],
  ["embrio", "Embriología", "basicas"],
  ["genetica", "Genética y Biología celular", "basicas"],
  ["bioquimica", "Bioquímica", "basicas"],
  ["fisio", "Fisiología", "basicas"],
  ["histo", "Histología", "basicas"],
  ["patologia", "Anatomía patológica", "basicas"],
  ["micro", "Microbiología y Parasitología", "basicas"],
  ["inmuno", "Inmunología", "basicas"],
  ["farmaco", "Farmacología", "basicas"],
  ["preventiva", "Salud pública, Epidemiología y Bioestadística", "basicas"],
  ["pedia", "Pediatría", "pedia"],
  ["obste", "Obstetricia", "gineobs"],
  ["gine", "Ginecología", "gineobs"],
  ["cardio", "Cardiología", "mi"],
  ["neumo", "Neumología", "mi"],
  ["digestivo", "Gastroenterología y Hepatología", "mi"],
  ["nefro", "Nefrología", "mi"],
  ["endocrino", "Endocrinología y Nutrición", "mi"],
  ["hemato", "Hematología y Oncología", "mi"],
  ["infecciosas", "Enfermedades infecciosas", "mi"],
  ["reuma", "Reumatología", "mi"],
  ["neuro", "Neurología", "mi"],
  ["psiq", "Psiquiatría", "mi"],
  ["derma", "Dermatología", "mi"],
  ["cirugia", "Cirugía general", "cirugia"],
  ["trauma", "Traumatología y Ortopedia", "cirugia"],
  ["uro", "Urología", "cirugia"],
  ["orl", "Otorrinolaringología", "cirugia"],
  ["oftalmo", "Oftalmología", "cirugia"],
  ["anestesia", "Anestesiología y Urgencias", "cirugia"],
  ["otras", "Sin clasificar", "otras"]].map(([id, nombre, area]) => ({id, nombre, area}));

/* DEMO · preguntas ESCRITAS PARA LA DEMOSTRACIÓN (no son preguntas oficiales del ENURM); sirven para probar la app sin datos */
const DEMO_PREG = [
  ['cardio', 'Varón de 58 años con dolor torácico opresivo de 2 horas de evolución y elevación del segmento ST en derivaciones inferiores. Llega a un hospital con sala de hemodinámica disponible. ¿Cuál es la estrategia de reperfusión de elección?', ['Angioplastia primaria.', 'Fibrinólisis y alta a las 24 horas.', 'Tratamiento médico y ergometría diferida.', 'Cirugía de revascularización urgente.'], 1],
  ['pedia', 'Lactante de 4 meses con rinorrea, tos y sibilancias desde hace 2 días, saturación del 96 % y buena tolerancia oral. Se diagnostica de bronquiolitis aguda leve. ¿Cuál es el tratamiento indicado?', ['Corticoides orales durante 5 días.', 'Medidas de soporte: lavados nasales, hidratación y vigilancia.', 'Amoxicilina oral.', 'Salbutamol nebulizado pautado cada 4 horas.'], 2],
  ['preventiva', 'En la evaluación de una prueba diagnóstica, ¿cómo se define la sensibilidad?', ['Proporción de sanos con resultado negativo.', 'Proporción de positivos que están realmente enfermos.', 'Proporción de enfermos con resultado positivo.', 'Proporción de negativos que están realmente sanos.'], 3],
  ['obste', 'Gestante de 34 semanas con preeclampsia con criterios de gravedad. Además del control de la tensión arterial, ¿qué fármaco se administra para prevenir la eclampsia?', ['Sulfato de magnesio.', 'Furosemida.', 'Diazepam en perfusión continua.', 'Ácido acetilsalicílico a dosis altas.'], 1],
  ['endocrino', 'Paciente con cetoacidosis diabética en tratamiento con sueroterapia. Antes y durante la perfusión de insulina, ¿qué ion debe vigilarse estrechamente porque la insulina lo desplaza al interior de la célula?', ['Sodio.', 'Calcio.', 'Potasio.', 'Cloro.'], 3],
  ['neumo', 'Politraumatizado con disnea intensa, hipotensión, ingurgitación yugular, ausencia de murmullo vesicular en el hemitórax derecho y desviación traqueal. ¿Cuál es la actuación inmediata?', ['Radiografía de tórax antes de cualquier maniobra.', 'Descompresión torácica urgente con aguja o toracostomía.', 'Intubación orotraqueal y ventilación con presión positiva sin más.', 'Tomografía computarizada torácica urgente.'], 2],
  ['hemato', 'Mujer de 35 años con astenia y anemia microcítica. ¿Qué parámetro de laboratorio es el más útil para confirmar una ferropenia en ausencia de inflamación?', ['Ferritina sérica baja.', 'Hierro sérico elevado.', 'Transferrina baja.', 'Reticulocitos elevados.'], 1],
  ['neuro', 'Paciente con ictus isquémico agudo sin contraindicaciones. ¿Hasta cuántas horas desde el inicio de los síntomas se acepta de forma general la trombólisis intravenosa con alteplasa en la ventana estándar?', ['1 hora.', '2 horas.', '4,5 horas.', '24 horas.'], 3],
  ['psiq', 'Paciente con trastorno bipolar estable con litio. ¿Cuál de estos fármacos tiende a elevar la litemia y obliga a vigilar los niveles?', ['Hidroclorotiazida.', 'Paracetamol.', 'Omeprazol.', 'Levotiroxina.'], 1],
  ['nefro', 'Paciente con potasio sérico de 7,2 mEq/L y ondas T picudas con ensanchamiento del QRS en el electrocardiograma. ¿Cuál es la primera medida para proteger el miocardio?', ['Gluconato cálcico intravenoso.', 'Resinas de intercambio por vía oral.', 'Furosemida intravenosa.', 'Restricción de potasio en la dieta.'], 1],
  ['derma', 'En el melanoma cutáneo localizado, sin afectación ganglionar, ¿cuál es el factor pronóstico más importante?', ['El diámetro de la lesión.', 'El espesor tumoral o índice de Breslow.', 'El color de la lesión.', 'La edad de aparición del nevus previo.'], 2],
  ['preventiva', 'Niño de 8 años con fiebre de 3 días, dolor abdominal intenso y vómitos persistentes durante una epidemia de dengue. ¿Cómo se clasifica este cuadro según la OMS?', ['Dengue sin signos de alarma.', 'Dengue con signos de alarma.', 'Dengue grave por choque.', 'Fiebre chikungunya.'], 2]
].map(([asig, enunciado, opciones, correcta], i) => ({id: 'demo-' + (i + 1), anio: 0, n: i + 1, asig, enunciado, opciones, correcta, anulada: false, imagen: false, demo: true}));

/* DEMO · recuentos FICTICIOS de 2015 a 2026 (no son datos reales): solo para ver la predicción funcionando */
function demoConteos() {
  const base = {preventiva: 8, pedia: 12, obste: 8, gine: 6, cardio: 5, neumo: 4, digestivo: 4, nefro: 3, endocrino: 4, hemato: 3, infecciosas: 5, reuma: 2, neuro: 3, psiq: 2, derma: 2, cirugia: 5, trauma: 2, uro: 1, orl: 1, oftalmo: 1, anestesia: 1, anatomia: 4, embrio: 2, genetica: 2, bioquimica: 2, fisio: 3, histo: 1, patologia: 2, micro: 4, inmuno: 1, farmaco: 3};
  const r = rng('demo-oraculoenurm'), c = {};
  for (let y = 2015; y <= 2026; y++) {
    c[y] = {};
    for (const k in base) { const tr = k === 'preventiva' ? (y - 2015) * 0.2 : k === 'anatomia' ? -(y - 2015) * 0.15 : 0; c[y][k] = Math.max(0, Math.round(base[k] + tr + (r() - 0.5) * 3)); }
  }
  return c;
}

let DATA = {real: false, areas: AREAS, asignaturas: ASIGS_BASE, preguntas: DEMO_PREG, conteos: demoConteos(), examenes: [], generado: null};
const areaDe = id => (DATA.asignaturas.find(a => a.id === id) || {}).area || 'otras';
const nombreArea = id => t((DATA.areas.find(a => a.id === id) || {nombre: id === 'otras' ? 'Sin clasificar' : id}).nombre);
const nombreAsig = id => t((DATA.asignaturas.find(a => a.id === id) || {nombre: id}).nombre);
/* Carga data/enurm.json (mismo origen, en GitHub Pages). Abierta como fichero local o sin datos todavía → DEMO */
async function cargaDatos() {
  try {
    const r = await fetch('data/enurm.json', {cache: 'no-cache'});
    if (!r.ok) throw 0;
    const j = await r.json();
    const ps = (j.preguntas || []).filter(q => q && q.enunciado && q.anio);
    if (ps.length < 100) throw 0;
    DATA = {real: true, areas: j.areas || AREAS, asignaturas: j.asignaturas || ASIGS_BASE, preguntas: ps, conteos: conteos(ps), examenes: j.examenes || [], generado: j.generado || null, clasificacion: j.clasificacion || ''};
    try { const a = await (await fetch('data/asignaturas.json', {cache: 'no-cache'})).json(); DATA.kws = Object.fromEntries((a.asignaturas || []).map(x => [x.id, x.kw || []])); } catch { DATA.kws = {}; }
  } catch { /* se queda el DEMO */ }
  return DATA;
}
