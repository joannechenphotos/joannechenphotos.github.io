// Moves the water of the pond. A canvas lies exactly over the still painting and
// redraws it each frame, bent a little by slow swells and by ripples that follow
// the pointer, with soft glints where the painting reflects the sky. If anything
// needed is missing, the canvas stays invisible and the still painting shows.

const CROP = [0.5, 0.72]; // same as object-position on .painting
const MAX_SCALE = 2; // canvas pixels per CSS pixel
const MAX_PIXELS = 3_600_000;
const MAX_SIDE = 4096;
const CELL = 6; // CSS pixels per simulation cell, larger on big screens
const MAX_CELLS = 40_000;
const SPEED = 125; // how fast ripples spread, CSS pixels per second
const REST = 600; // steps after the last touch until the ripples are gone
const DROPS = 16; // places that can stir the water at the same time
const BEAT = 21; // steps for one bob of a drop, which sets the distance between its rings

const VERTEX = `#version 300 es
void main() { gl_Position = vec4(vec2(gl_VertexID & 1, gl_VertexID >> 1) * 4. - 1., 0., 1.); }`;

// One step of the wave equation. r = height, g = speed. Row 0 is the top of the pond.
const STEP = `#version 300 es
precision highp float;
uniform highp sampler2D state;
uniform vec2 spread;  // waves travel slower up and down: the pond is seen at an angle
uniform vec3 drops[${DROPS}]; // position in cells, force
uniform float radius; // in cells
out vec4 next;
void main() {
  ivec2 at = ivec2(gl_FragCoord.xy), end = textureSize(state, 0) - 1;
  vec2 c = texelFetch(state, at, 0).rg;
  vec2 x = texelFetch(state, ivec2(max(at.x - 1, 0), at.y), 0).rg + texelFetch(state, ivec2(min(at.x + 1, end.x), at.y), 0).rg - 2. * c;
  vec2 y = texelFetch(state, ivec2(at.x, max(at.y - 1, 0)), 0).rg + texelFetch(state, ivec2(at.x, min(at.y + 1, end.y)), 0).rg - 2. * c;
  float speed = c.g + spread.x * x.r + spread.y * y.r + .012 * (x.g + y.g);
  for (int i = 0; i < ${DROPS}; i++) {
    vec2 p = (gl_FragCoord.xy - drops[i].xy) * vec2(1., 1.6) / radius;
    speed -= drops[i].z * exp(-dot(p, p));
  }
  // Waves die out, and faster at the borders so they don't bounce back
  vec2 rim = min(gl_FragCoord.xy, vec2(end) + 1. - gl_FragCoord.xy);
  speed *= .993 - .12 * (1. - smoothstep(0., 8., min(rim.x, rim.y)));
  next = vec4((c.r + speed) * .998, speed, 0., 1.);
}`;

const DRAW = `#version 300 es
precision highp float;
uniform sampler2D painting, mask, noise;
uniform highp sampler2D state;
uniform vec2 size;    // the pond, in CSS pixels
uniform vec3 canvas;  // canvas width and height, blur level of the painting
uniform vec4 crop;    // CSS pixels to painting: scale, offset
uniform vec2 cell;    // CSS pixels per simulation cell
uniform float time;
out vec4 color;
vec4 drift(vec2 p) { vec2 i = floor(p), f = p - i; return texture(noise, (i + f * f * (3. - 2. * f) + .5) / 64.); }
float light(vec3 c) { return dot(c, vec3(.3, .59, .11)); }
void main() {
  vec2 at = vec2(gl_FragCoord.x, canvas.y - gl_FragCoord.y) / canvas.xy;
  vec2 px = at * size, uv = px * crop.xy + crop.zw, one = cell / size;
  float water = texture(mask, uv).r;
  float near = mix(.45, 1., clamp(uv.y, 0., 1.)); // the far water moves less

  vec2 slope = vec2(
    texture(state, at + vec2(one.x, 0.)).r - texture(state, at - vec2(one.x, 0.)).r,
    texture(state, at + vec2(0., one.y)).r - texture(state, at - vec2(0., one.y)).r) / (2. * cell);
  vec2 q = px * vec2(1., 2.4) / 120.;
  vec2 swell = drift(q + time * vec2(.16, .05)).xy + drift(q * 1.8 - time * vec2(.12, -.09)).zw - 1.;
  vec2 bend = slope * 100.;
  bend /= 1. + length(bend) / 4.;
  bend = (bend + swell * vec2(2.8, 1.8) * near) * mix(.08, 1., water); // lily pads barely move
  vec2 to = uv + bend * crop.xy;
  vec3 c = texture(painting, to, -.5).rgb;

  // Sunlight: short, flat dabs that drift, gather in patches, and catch on the raised paint
  vec3 around = textureLod(painting, uv, canvas.z).rgb;
  float sky = smoothstep(.45, .62, around.b) * smoothstep(.10, .24, around.b - around.r) * water;
  vec2 g = (px + bend * 3.) / vec2(44., 11.) / mix(.6, 1., near);
  float dab = drift(g + time * vec2(.22, .10)).r * drift(g * .71 - time * vec2(.17, .06)).g;
  float patches = smoothstep(.42, .72, drift(q * .55 + time * vec2(-.05, .03)).b);
  float ridge = .3 + .7 * smoothstep(-.03, .10, light(c) - light(around));
  float glint = smoothstep(.40, .75, dab) * patches * ridge * sky * .55;
  c += (vec3(1., .95, .82) - c) * glint;

  // Ripples show as a lighter and a darker side
  float side = -(slope.x * .5 + slope.y) * 11. * mix(.1, 1., water);
  side /= 1. + abs(side);
  c += c * side * (side > 0. ? .26 : .16);
  color = vec4(c, 1.);
}`;

function program(gl: WebGL2RenderingContext, source: string) {
  const p = gl.createProgram();
  for (const [type, text] of [[gl.VERTEX_SHADER, VERTEX], [gl.FRAGMENT_SHADER, source]] as const) {
    const shader = gl.createShader(type)!;
    gl.shaderSource(shader, text);
    gl.compileShader(shader);
    gl.attachShader(p, shader);
  }
  gl.linkProgram(p);
  if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(`Water: ${gl.getProgramInfoLog(p)}`);
  return { p, at: (name: string) => gl.getUniformLocation(p, name) };
}

function texture(gl: WebGL2RenderingContext, filter: number, wrap: number) {
  const t = gl.createTexture();
  gl.bindTexture(gl.TEXTURE_2D, t);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, filter);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, wrap);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, wrap);
  return t;
}

/** Everything that lives on the graphics card, or null if this browser can't do it. */
function createWater(gl: WebGL2RenderingContext, pond: HTMLElement) {
  if (!gl.getExtension('EXT_color_buffer_float') && !gl.getExtension('EXT_color_buffer_half_float')) return null;
  const canvas = gl.canvas as HTMLCanvasElement;
  const step = program(gl, STEP);
  const draw = program(gl, DRAW);

  const painting = texture(gl, gl.LINEAR_MIPMAP_LINEAR, gl.CLAMP_TO_EDGE);
  const mask = texture(gl, gl.LINEAR, gl.CLAMP_TO_EDGE);
  const noise = texture(gl, gl.LINEAR, gl.REPEAT);
  let seed = 1906;
  const grain = Uint8Array.from({ length: 64 * 64 * 4 }, () => (seed = (seed * 48271) % 2147483647) >> 8);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, 64, 64, 0, gl.RGBA, gl.UNSIGNED_BYTE, grain);

  const states = [0, 1].map(() => ({ tex: texture(gl, gl.LINEAR, gl.CLAMP_TO_EDGE), buffer: gl.createFramebuffer() }));
  let grid = [0, 0];
  let size = [0, 0];
  let art = [0, 0];
  let time = 0;
  let quality = 1;
  let quiet = REST;
  let drops: { x: number; y: number; strength: number; fade: number; age: number }[] = [];

  /** Makes the simulation fit the pond. False if the graphics card refuses the format. */
  function shape() {
    const cell = Math.max(CELL, Math.sqrt((size[0] * size[1]) / MAX_CELLS));
    const wanted = size.map((s) => Math.max(8, Math.round(s / cell)));
    if (wanted[0] === grid[0] && wanted[1] === grid[1]) return true;
    grid = wanted;
    quiet = REST;
    for (const s of states) {
      gl.bindTexture(gl.TEXTURE_2D, s.tex);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, grid[0], grid[1], 0, gl.RGBA, gl.HALF_FLOAT, null);
      gl.bindFramebuffer(gl.FRAMEBUFFER, s.buffer);
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, s.tex, 0);
      if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) return false;
    }
    return true;
  }

  const use = (unit: number, tex: WebGLTexture | null, where: WebGLUniformLocation | null) => {
    gl.activeTexture(gl.TEXTURE0 + unit);
    gl.bindTexture(gl.TEXTURE_2D, tex);
    gl.uniform1i(where, unit);
  };

  return {
    get quality() { return quality; },
    get info() { return { canvas: [canvas.width, canvas.height], grid, art, quality, resting: quiet >= REST }; },
    load(image: ImageBitmap, isMask = false) {
      gl.activeTexture(gl.TEXTURE0);
      gl.bindTexture(gl.TEXTURE_2D, isMask ? mask : painting);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, image);
      if (isMask) return;
      gl.generateMipmap(gl.TEXTURE_2D);
      art = [image.width, image.height];
    },
    /** Fits canvas and simulation to the pond. Lower quality means fewer pixels. */
    resize(newQuality = quality) {
      quality = newQuality;
      size = [pond.clientWidth, pond.clientHeight];
      const scale = quality * Math.min(devicePixelRatio, MAX_SCALE, Math.sqrt(MAX_PIXELS / (size[0] * size[1])), MAX_SIDE / Math.max(...size));
      const [w, h] = size.map((s) => Math.round(s * scale));
      if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
      return shape();
    },
    /** Something touches the water here (CSS pixels) and bobs until it has faded (steps). */
    touch(x: number, y: number, strength: number, fade = BEAT) {
      drops = [...drops, { x, y, strength, fade, age: 0 }].slice(-DROPS);
      if (quiet >= REST) {
        gl.clearColor(0, 0, 0, 0);
        for (const s of states) { gl.bindFramebuffer(gl.FRAMEBUFFER, s.buffer); gl.clear(gl.COLOR_BUFFER_BIT); }
      }
      quiet = 0;
    },
    step() {
      if (quiet >= REST) return;
      quiet++;
      const cell = [size[0] / grid[0], size[1] / grid[1]];
      const pace = (SPEED / 60 / cell[0]) ** 2;
      gl.bindFramebuffer(gl.FRAMEBUFFER, states[1].buffer);
      gl.viewport(0, 0, grid[0], grid[1]);
      gl.useProgram(step.p);
      use(0, states[0].tex, step.at('state'));
      gl.uniform2f(step.at('spread'), pace, pace * 0.36);
      const forces = new Float32Array(DROPS * 3);
      drops.forEach((d, i) => {
        const force = d.strength * Math.cos((d.age / BEAT) * 2 * Math.PI) * Math.exp(-d.age / d.fade);
        forces.set([d.x / cell[0], d.y / cell[1], force], i * 3);
        d.age++;
      });
      drops = drops.filter((d) => d.age < d.fade * 5);
      gl.uniform3fv(step.at('drops'), forces);
      gl.uniform1f(step.at('radius'), Math.max(1.8, 13 / cell[0]));
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      states.reverse();
    },
    /** Paints the part of the pond between two heights (CSS pixels from its top). */
    draw(seconds: number, top: number, bottom: number) {
      time += seconds;
      const [w, h] = [canvas.width, canvas.height];
      // The same cover crop the browser gives the still painting
      const cover = Math.max(size[0] / art[0], size[1] / art[1]);
      const [aw, ah] = art.map((a) => a * cover);
      gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      gl.viewport(0, 0, w, h);
      const [from, to] = [bottom, top].map((y) => Math.round(h - (y / size[1]) * h));
      gl.enable(gl.SCISSOR_TEST);
      gl.scissor(0, from, w, Math.max(0, to - from));
      gl.useProgram(draw.p);
      use(0, painting, draw.at('painting'));
      use(1, mask, draw.at('mask'));
      use(2, noise, draw.at('noise'));
      use(3, states[0].tex, draw.at('state'));
      gl.uniform2f(draw.at('size'), size[0], size[1]);
      gl.uniform3f(draw.at('canvas'), w, h, Math.log2(art[0] / 47));
      gl.uniform4f(draw.at('crop'), 1 / aw, 1 / ah, -((size[0] - aw) * CROP[0]) / aw, -((size[1] - ah) * CROP[1]) / ah);
      gl.uniform2f(draw.at('cell'), size[0] / grid[0], size[1] / grid[1]);
      gl.uniform1f(draw.at('time'), time);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      gl.disable(gl.SCISSOR_TEST);
    },
  };
}

const pond = document.querySelector<HTMLElement>('.pond')!;
const still = pond.querySelector<HTMLImageElement>('.painting')!;
const canvas = pond.querySelector<HTMLCanvasElement>('.water')!;
const calm = matchMedia('(prefers-reduced-motion: reduce)');

let gl: WebGL2RenderingContext | null = null;
let water: ReturnType<typeof createWater> = null;
let onScreen = true;
let frame = 0;
let before = 0;
let owed = 0; // simulation time not yet stepped
let unpainted = 0; // time since the canvas was last painted
let slow = 0;

function paint(seconds: number) {
  // Only the visible part, with some to spare for scrolling between frames
  const { top } = pond.getBoundingClientRect();
  const spare = innerHeight * 0.3;
  water!.draw(seconds, Math.max(0, -top - spare), Math.min(pond.clientHeight, innerHeight - top + spare));
}

function tick(now: number) {
  frame = requestAnimationFrame(tick);
  const passed = Math.min(now - before, 100) / 1000;
  before = now;
  owed = Math.min(owed + passed, 3 / 60);
  for (; owed >= 1 / 120; owed -= 1 / 60) water!.step();
  // Slow water gains nothing from more than about 60 pictures a second, and on a
  // 120 Hz screen painting every frame would double the work and the battery use.
  unpainted += passed;
  if (unpainted >= 0.013) {
    paint(unpainted);
    unpainted = 0;
  }
  // Graphics too slow for this many pixels: use fewer. Pauses longer than 0.1 s are not slowness.
  if (passed < 0.1) slow = Math.max(0, slow + (passed > 0.024 ? 1 : -1));
  if (slow > 45 && water!.quality > 0.5) {
    slow = 0;
    water!.resize(water!.quality * 0.8);
    paint(0);
  }
}

/** Starts or stops the loop, depending on whether anyone can see the water. */
function update() {
  const run = !!water && onScreen && !document.hidden && !calm.matches;
  canvas.classList.toggle('moving', !!water && !calm.matches);
  if (run && !frame) {
    before = performance.now();
    frame = requestAnimationFrame(tick);
  } else if (!run && frame) {
    cancelAnimationFrame(frame);
    frame = 0;
  }
}

const picture = async (img: HTMLImageElement) => {
  // Not img.decode(): that waits for as long as the page is in a background tab
  if (!img.complete) await new Promise((done, fail) => { img.onload = done; img.onerror = fail; });
  return createImageBitmap(img);
};

let starting = false;
async function start() {
  if (water || starting || calm.matches) return;
  starting = true;
  try {
    // In development, /?still shows the page as browsers without WebGL2 see it
    if (import.meta.env.DEV && location.search === '?still') return;
    gl ??= canvas.getContext('webgl2', { antialias: false, depth: false });
    if (!gl || gl.isContextLost()) return;
    const made = createWater(gl, pond);
    if (!made || !made.resize()) return;
    const shape = new Image();
    shape.src = canvas.dataset.mask!;
    const [art, mask] = await Promise.all([picture(still), picture(shape)]);
    made.load(art);
    made.load(mask, true);
    if (gl.isContextLost()) return;
    water = made;
    water.resize();
    paint(0);
    update();
  } catch (error) {
    if (import.meta.env.DEV) console.warn(error); // the still painting stays
  } finally {
    starting = false;
  }
}

function resize() {
  if (!water) return;
  if (!water.resize()) water = null;
  else paint(0); // resizing clears the canvas, so repaint at once
  update();
}

canvas.addEventListener('webglcontextlost', (event) => {
  event.preventDefault(); // allows the browser to give it back later
  water = null;
  update();
});
canvas.addEventListener('webglcontextrestored', start);
calm.addEventListener('change', () => { start(); update(); });
document.addEventListener('visibilitychange', update);
new IntersectionObserver(([entry]) => { onScreen = entry.isIntersecting; update(); }).observe(pond);
new ResizeObserver(resize).observe(pond);
// A larger window can make the browser load a sharper copy of the painting
still.addEventListener('load', async () => {
  if (!water) return void start();
  const art = await picture(still).catch(() => null);
  if (art) water?.load(art);
});

// The pointer is followed on the window: the flowers and the welcome window lie above the canvas.
let last: { x: number; y: number } | null = null;
const place = (event: PointerEvent) => {
  const box = pond.getBoundingClientRect();
  return { x: event.clientX - box.left, y: event.clientY - box.top };
};
addEventListener('pointermove', (event) => {
  if (!frame) return void (last = null);
  const now = place(event);
  const moved = last ? Math.hypot(now.x - last.x, now.y - last.y) : 0;
  if (last && moved < 30) return; // one drop every 30 pixels
  if (last) water!.touch(now.x, now.y, Math.min(0.11 + moved / 500, 0.2), 9); // quick to fade: many follow
  last = now;
}, { passive: true });
addEventListener('pointerdown', (event) => {
  last = place(event);
  if (frame) water!.touch(last.x, last.y, 0.34);
}, { passive: true });
for (const type of ['pointerup', 'pointercancel'] as const) {
  addEventListener(type, (event) => { if (event.pointerType !== 'mouse') last = null; }, { passive: true });
}
document.documentElement.addEventListener('pointerleave', () => { last = null; });

start();

if (import.meta.env.DEV) {
  // For checking by hand from the console: step frames, touch the water, read sizes, lose the graphics card
  Object.assign(window, {
    __water: {
      step(n = 1) { for (let i = 0; i < n; i++) { water!.step(); paint(1 / 60); } },
      poke(x: number, y: number, strength = 0.34) { water!.touch(x, y, strength); },
      get info() { return { ...water?.info, running: !!frame }; },
      lose: () => gl!.getExtension('WEBGL_lose_context'),
    },
  });
}
