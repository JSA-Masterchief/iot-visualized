// Starter-sketch text shared by the planner and the Circuit Builder.

// Arduino pin number from a board pin's printed name: IO21 / GPIO21 / GP21 / D13 / 21 -> 21, A0 -> A0.
export function arduinoPin(bp) {
  const n = String(bp.name).trim();
  let m = n.match(/^(?:GPIO|IO|GP|D)?(\d+)$/i);
  if (m) return m[1];
  m = n.match(/^A(\d+)$/i);
  return m ? `A${m[1]}` : null;
}

// rows: [{ partId, partName, pin: {id, name}, bp: boardPin }] for every signal wire from a part to the board.
// libraries: optional list of Arduino library names to mention.
export function starterSketch(board, rows, { link = 'https://jsa-masterchief.github.io/iot-visualized/plan/', libraries = [], tool = 'IoT Visualized' } = {}) {
  const lines = [`// Pin plan for ${board.name}, made with ${tool} (${link}).`,
    `// Check each pin against the board's page before you wire it.`];
  if (libraries.length) lines.push(`// Libraries to install: ${libraries.join(', ')}.`);
  lines.push('');
  const seen = new Set();
  for (const { partId, partName, pin, bp } of rows) {
    // a C++ identifier cannot start with a digit (74hc595 -> IC_74HC595)
    const tag = partId.toUpperCase().replace(/[^A-Z0-9]+/g, '_').replace(/^(?=\d)/, 'IC_');
    let id = `${tag}_${pin.id.toUpperCase().replace(/[^A-Z0-9]+/g, '_')}`;
    for (let k = 2; seen.has(id); k++) id = `${tag}_${pin.id.toUpperCase().replace(/[^A-Z0-9]+/g, '_')}_${k}`;
    seen.add(id);
    const n = arduinoPin(bp);
    lines.push(n ? `const int ${id} = ${n};   // ${pin.name} -> ${bp.name}`
                 : `// ${partName} ${pin.name} -> ${bp.name} (no Arduino pin number for this pad)`);
  }
  lines.push('', 'void setup() {', '  Serial.begin(115200);', '}', '', 'void loop() {', '}');
  return lines.join('\n');
}
