// From the website root, using Blender 4.5 and the site's existing Sharp dependency:
//   Render the 512 px frames with artwork/render.py first.
//   node artwork/pack-icon.mjs /tmp/rb-icon [higher-resolution-first-frame.png]
// Frame 73 repeats the first pose. Keep the frame count in sync with Header.astro.
import { join } from "node:path";
import sharp from "sharp";

const directory = process.argv[2];
if (!directory) throw new Error("Pass the directory of rendered PNG frames.");

async function packTurn(size, columns, filename, encoding) {
  const rows = 72 / columns;
  const frames = [];
  for (let frame = 1; frame <= 72; frame++) {
    const name = String(frame).padStart(4, "0") + ".png";
    const input = await sharp(join(directory, name)).resize(size, size).png().toBuffer();
    const index = frame - 1;
    frames.push({ input, left: (index % columns) * size, top: Math.floor(index / columns) * size });
  }
  await sharp({
    create: { width: columns * size, height: rows * size, channels: 4, background: "#00000000" },
  })
    .composite(frames)
    .webp({ ...encoding, effort: 6 })
    .toFile(join("public/assets", filename));
}

await packTurn(88, 72, "runebender-turn.webp", { quality: 60, alphaQuality: 14 });
await packTurn(512, 8, "runebender-turn-512.webp", { quality: 76, alphaQuality: 90 });

// Use the same pose and lighting for the header and favicon.
const still = process.argv[3] ?? join(directory, "0001.png");
await sharp(still)
  .resize(192, 192)
  .png({ compressionLevel: 9, palette: true, dither: 0 })
  .toFile("public/assets/runebender-app-icon.png");

await sharp(still)
  .resize(768, 768, { withoutEnlargement: true })
  .webp({ quality: 85, alphaQuality: 95, effort: 6 })
  .toFile("public/assets/runebender-masthead.webp");
