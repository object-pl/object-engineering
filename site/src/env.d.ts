declare module "*.md?raw" { const s: string; export default s; }
declare module "*.svg?raw" { const s: string; export default s; }
declare module "../../diagrams/makigami-hover.js" { export function attachMakigamiHover(svg: Element): void; }
