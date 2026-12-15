// From the website root, using Blender 4.5 and the site's existing Sharp dependency:
//   blender -b artwork/Runebender.blend -o '/tmp/rb-icon/####' -s 1 -e 72 -a
//   node artwork/pack-icon.mjs /tmp/rb-icon [higher-resolution-first-frame.png]
// Frame 73 repeats the first pose. Keep the frame count in sync with Header.astro.
import { join } from "node:path";
import sharp from "sharp";

const directory = process.argv[2];
if (!directory) throw new Error("Pass the directory of rendered PNG frames.");

async function packTurn(size, filename) {
  const frames = [];
  for (let frame = 1; frame <= 72; frame++) {
    const name = String(frame).padStart(4, "0") + ".png";
    const input = await sharp(join(directory, name)).resize(size, size).png().toBuffer();
    frames.push({ input, left: (frame - 1) * size, top: 0 });
  }
  await sharp({
    create: { width: frames.length * size, height: size, channels: 4, background: "#00000000" },
  })
    .composite(frames)
    .webp({ quality: 60, alphaQuality: 14, effort: 6 })
    .toFile(join("public/assets", filename));
}

await packTurn(88, "runebender-turn.webp");
await packTurn(224, "runebender-turn-large.webp");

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
