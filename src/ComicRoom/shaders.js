// Pass 1 draws lit colour plus a G-buffer. Pass 2 "prints" it like a comic page.
// Colours are handled by hand: textures are sampled raw and converted here.
const COMMON = /* glsl */ `
  float hash(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
  float vnoise(vec2 p) {
    vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
    return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
  }
  float luma(vec3 c) { return dot(c, vec3(.2126, .7152, .0722)); }
  vec3 toLinear(vec3 c) { return mix(c / 12.92, pow((c + .055) / 1.055, vec3(2.4)), step(.04045, c)); }
  vec3 toSRGB(vec3 c) { c = clamp(c, 0., 1.); return mix(c * 12.92, 1.055 * pow(c, vec3(1. / 2.4)) - .055, step(.0031308, c)); }
`;

// A wall that blocks the view breaks up into halftone dots instead of popping out.
const DISSOLVE = /* glsl */ `
  uniform float uFade, uDotSize;
  void dissolve() {
    if (uFade > .999) return;
    vec2 g = mat2(.866, .5, -.5, .866) * gl_FragCoord.xy / uDotSize;
    if (length(fract(g) - .5) * 1.42 > uFade) discard;
  }
`;

// Value noise read from a 64px texture instead of computed per pixel.
const GRAIN = /* glsl */ `
  uniform sampler2D tNoise;
  float grain(vec2 p) { vec2 i = floor(p), f = p - i; f = f * f * (3. - 2. * f); return texture(tNoise, (i + f + .5) / 64.).r; }
`;

// Halftone "transparency" for things that need soft edges in the G-buffer.
const SCREEN_DOTS = /* glsl */ `
  bool screened(float amount) { vec2 g = mat2(.819, .574, -.574, .819) * gl_FragCoord.xy / (uDotSize * .55); return length(fract(g) - .5) * 1.42 > amount; }
`;

export const roomVertex = /* glsl */ `
  in vec2 uv1;
  #ifdef ART
  in vec2 uv2; out vec2 vArt;
  #endif
  uniform float uGrow, uTime;
  out vec2 vUv; out float vId; out vec3 vN; out vec3 vWN; out vec3 vP;
  void main() {
    vUv = uv; vId = uv1.x; vec3 p = position;
    #ifdef ART
    vArt = uv2;
    #endif
    #ifdef BAKED
    // uv1.y says how a point moves: 0 still, up to .5 a plant swaying in the draught, above .5 something that breathes
    float move = 1. - uv1.y; vec3 wp = (modelMatrix * vec4(p, 1.)).xyz;
    if (move > .5) p.y += (move - .5) * .022 * sin(uTime * 1.5);
    else if (move > .003) p += move * .075 * vec3(sin(uTime * .9 + wp.x * 2.7 + wp.z * 1.9), .35 * sin(uTime * 1.3 + wp.x * 5.), cos(uTime * .7 + wp.y * 3.1 + wp.x));
    #endif
    vec4 world = modelMatrix * vec4(p + normal * uGrow, 1.); vP = world.xyz;
    vN = normalize(normalMatrix * normal); vWN = mat3(modelMatrix) * normal;
    gl_Position = projectionMatrix * viewMatrix * world;
  }
`;

export const roomFragment = /* glsl */ `
  layout(location = 0) out vec4 gColor;  // rgb: sRGB colour, a: light level 0..1
  layout(location = 1) out vec4 gData;   // rg: view normal, b: object id, a: hatching
  in vec2 vUv; in float vId; in vec3 vN; in vec3 vWN; in vec3 vP;
  #ifdef ART
  in vec2 vArt; uniform sampler2D uArt;
  #endif
  uniform sampler2D uAlbedo, uBase, uSun, uLate, uEarly, uLamps, uExtra, uEach1, uEach2; uniform vec3 uLowGain[5];
  uniform float uNightMix, uDay, uLow, uDawn, uComic, uEach; uniform vec3 uGain; uniform vec4 uSunGain; uniform vec3 uOwn[6], uLight[6];   // one colour per lamp group, already dimmed   // sky, then red, green and blue of the sun
  ${COMMON}
  ${GRAIN}
  ${DISSOLVE}
  vec3 decode(vec3 c) { return c * c * 4.; }
  float lines(float x, float w) { float d = abs(fract(x) - .5); float a = fwidth(x) * .8; return 1. - smoothstep(w * .5 - a, w * .5 + a, d); }
  void main() {
    dissolve();
    #ifdef ART
    vec3 albedo = toLinear(texture(uArt, vArt).rgb);
    #else
    vec3 albedo = toLinear(texture(uAlbedo, vUv).rgb);
    #endif
    vec3 lamps = decode(texture(uLamps, vUv).rgb), extra = decode(texture(uExtra, vUv).rgb);
    vec3 dim = decode(texture(uBase, vUv).rgb), outside = dim * uGain;
    float direct = 0.;
    if (uDay > .001) {
      vec3 sunlit = vec3(0.); float beams = 0.;
      if (uLow < .999) {
        // the sun is baked together with the sky, but much redder, so it can be told apart and turned up. Colors as in build_room.py
        vec3 sky = decode(texture(uSun, vUv).rgb), beam = vec3(1., .74, .42); float s = clamp((sky.r - .8 * sky.b) * 1.5, 0., sky.r); sky = max(sky - s * beam, 0.);
        sunlit = sky * uSunGain.x + s * beam * uSunGain.yzw; beams = smoothstep(.34, .62, s);
      }
      if (uLow > .001) {   // low sun, in the afternoon or early morning. Straight in, bounced and from the window are stored apart (bake_sun.py)
        vec3 g = decode(mix(texture(uLate, vUv).rgb, texture(uEarly, vUv).rgb, uDawn)); sunlit = mix(sunlit, g.r * uLowGain[0] + g.g * uLowGain[1] + g.b * uLowGain[2] + dim * uLowGain[3], uLow); beams = mix(beams, smoothstep(.13, .25, g.r), uLow);
      }
      outside = mix(outside, sunlit, uDay); direct = beams * uDay;
    }
    vec3 bulbs = lamps.r * uLight[0] + lamps.b * uLight[2];
    if (uEach > .001) {   // every lamp on its own, once those textures are here
      vec3 a = decode(texture(uEach1, vUv).rgb), b = decode(texture(uEach2, vUv).rgb); bulbs = mix(bulbs, a.r * uOwn[0] + a.g * uOwn[1] + a.b * uOwn[2] + b.r * uOwn[3] + b.g * uOwn[4] + b.b * uOwn[5], uEach);
    }
    vec3 light = outside + bulbs + lamps.g * uLight[1] + extra.r * uLight[3] + extra.g * uLight[4] + extra.b * uLight[5];

    float hot = luma(light); light = mix(light, vec3(hot) * vec3(1.10, 1., .84), mix(smoothstep(.45, 2., hot) * .62, smoothstep(.9, 3.2, hot) * .55, uDay));   // very bright spots turn cream, not yellow

    // surface-anchored 2D coordinates, so brush marks and hatching stick to objects
    vec3 an = abs(vWN); vec2 q = an.y > max(an.x, an.z) ? vP.xz : (an.x > an.z ? vP.zy : vP.xy);
    light *= mix(1., clamp(pow(max(luma(light), .001) / .55, mix(.52, .38, uDay)), mix(.30, .45, uDay), 1.5), .85);   // deepen shadows, push lights
    float tone = 1. - exp(-luma(light) * mix(mix(1.2, 1.15, uNightMix), 1.5, uDay));   // darker in the evening, so that every lamp makes its own pool of light
    // light falls off in brushy steps instead of a smooth gradient
    float brush = grain(q * vec2(9., 26.)) * .6 + grain(q * vec2(31., 70.)) * .4 - .5;
    float stepped = clamp((floor(tone * 6. + brush * .9) + .5) / 6., .04, 1.);
    float t2 = mix(tone, mix(tone, stepped, .62), uComic);
    light *= t2 / max(tone, .02);
    // shadows drift to violet, lights to warm
    vec3 graded = light * mix(mix(vec3(.90, .84, 1.22), mix(vec3(1., .90, 1.02), mix(vec3(1.10, .92, .82), vec3(1.08, .89, .95), uDawn), uLow), uDay), mix(vec3(1.06, 1.01, .92), mix(vec3(1.10, 1.01, .84), mix(vec3(1.14, 1.02, .78), vec3(1.12, 1., .88), uDawn), uLow), uDay), smoothstep(.1, .6, t2));
    light = mix(light, graded, uComic);
    #ifdef ART
    light = mix(light, luma(light) * vec3(1.12, 1., .84), .6 * (1. - uDay));      // pictures and logos keep their colours under warm lamps
    float warm = 0.;
    #else
    float warm = clamp((light.r - light.b) / max(light.r, .05), 0., 1.) * smoothstep(.25, .85, t2) * smoothstep(.02, .16, albedo.b - albedo.r) * (1. - uDay);      // near a lamp the blue walls turn amber
    #endif
    vec3 c = mix(albedo, luma(albedo) * vec3(2.1, 1.02, .86) + .015, warm * .62 * uComic) * light; float l = luma(c); c = max(mix(vec3(l), c, 1. + .16 * uComic), 0.);
    c = c * (1. + c * .12) / (1. + c * .32);
    // sunbeams: a flat, golden shape with a hard edge. The low sun washes colors out to a pale yellow or pink
    vec3 noon = c * vec3(1.18, 1.12, .92) + (albedo * .5 + .06) * uSunGain.yzw * vec3(.105, .074, .034), low = (albedo * .62 + .40) * uLowGain[4];
    c = mix(c, mix(noon, max(c, low), uLow), direct);

    // hatching: world-anchored strokes that keep a steady width on screen
    float px = max(length(fwidth(q)), 1e-5); float lod = log2(1. / (px * 9.)); float f0 = exp2(floor(lod)); float bl = fract(lod);
    vec2 h = q + (grain(q * 7.) - .5) * .02; float dark = smoothstep(.40, .06, t2 + brush * .10);
    float a1 = mix(lines((h.x + h.y) * f0, dark * .5), lines((h.x + h.y) * f0 * 2., dark * .5), bl);
    float deep = smoothstep(.17, .02, t2); float a2 = mix(lines((h.x - h.y) * f0, deep * .45), lines((h.x - h.y) * f0 * 2., deep * .45), bl);
    gColor = vec4(toSRGB(c), min(t2, .95));
    gData = vec4(normalize(vN).xy * .5 + .5, vId, max(a1 * step(.02, dark), a2 * step(.02, deep)));
  }
`;

const GLOW_IO = /* glsl */ `
  layout(location = 0) out vec4 gColor; layout(location = 1) out vec4 gData;
  in vec2 vUv; in float vId; in vec3 vN; in vec3 vWN; in vec3 vP;
  uniform float uOn, uSeed, uTime;
  ${DISSOLVE}
`;

export const glowFragment = /* glsl */ `
  ${GLOW_IO}
  uniform vec3 uColor, uOff; uniform float uTwinkle, uHot;
  void main() {
    dissolve();
    vec3 c = mix(uColor, vec3(1., .97, .86), pow(abs(normalize(vN).z), 3.) * uHot);   // lamps are hottest in the middle
    float t = 1. - uTwinkle * (.5 + .5 * sin(uTime * 1.7 + vP.x * 23. + vP.z * 17.));
    gColor = vec4(mix(uOff, c * t, uOn), uOn > .5 ? 1. : .58); gData = vec4(normalize(vN).xy * .5 + .5, uSeed, 0.);
  }
`;

// The lava lamp: soft blobs that rise, meet and part, worked out across the glass as the camera sees it.
export const lavaFragment = /* glsl */ `
  ${GLOW_IO}
  uniform vec4 uLamp;   // middle x and z, bottom, height
  void main() {
    dissolve();
    vec2 out2 = vP.xz - uLamp.xy, eye = normalize(cameraPosition.xz - uLamp.xy);
    float x = dot(out2, vec2(-eye.y, eye.x)) / .035, h = (vP.y - uLamp.z) / uLamp.w;   // -1 to 1 across, 0 to 1 up
    float wax = .34 / (.10 + h * 7.) + .10 / (.10 + (1. - h) * 9.);   // some always rests at the bottom, and a little at the top
    for (int i = 0; i < 6; i++) {
      float k = float(i), t = uTime * (.13 + .021 * k) + k * 1.9, r = .30 + .10 * sin(k * 2.4);
      vec2 p = vec2(sin(t * 1.3 + k * 2.) * .34, .5 - .47 * cos(t + .35 * sin(t * 2.)));
      vec2 d = vec2(x - p.x, (h - p.y) * 4.3 * (1. - .25 * abs(sin(t)))); wax += r * r / (dot(d, d) + .02);
    }
    float in1 = step(1., wax), rim = smoothstep(1., 2.4, wax);
    vec3 liquid = mix(vec3(.93, .16, .40), vec3(.42, .09, .52), smoothstep(-.05, .95, h)), blob = mix(vec3(1., .52, .16), vec3(1., .86, .42), max(rim, 1. - h * 1.6));
    vec3 lit = mix(liquid, blob, in1), dark = mix(vec3(.30, .17, .40), vec3(.62, .34, .36), in1);
    gColor = vec4(mix(dark, lit, uOn), uOn > .5 ? 1. : .58); gData = vec4(normalize(vN).xy * .5 + .5, uSeed + in1 * .06, 0.);
  }
`;

const DROPS = /* glsl */ `
  // moving and resting drops on the pane: xy bends the view, z marks the drop
  vec3 drops(vec2 p, float t) {
    vec3 o = vec3(0.);
    for (int i = 0; i < 2; i++) {
      float s = i == 0 ? 15. : 27.; vec2 g = p * s + float(i) * 7.3, c = floor(g); float h = hash(c), life = fract(h * 7. + t * .05);
      vec2 f = g - c - .5 - (vec2(hash(c + 3.1), hash(c + 9.7)) - .5) * .5; float r = .27 * h * smoothstep(0., .15, life) * smoothstep(1., .7, life);
      float m = smoothstep(r, r * .55, length(f)); o += vec3(f * m, m);
    }
    float col = floor(p.x * 9.), h = hash(vec2(col, 4.)); float y = fract(p.y * .55 + t * (.05 + .06 * h) + h * 9.);
    vec2 f = vec2(fract(p.x * 9.) - .5 - .22 * sin(p.y * 9. + h * 40.), (y - .5) * 9.); float run = step(.45, h);
    float head = smoothstep(.17, .08, length(f * vec2(1., .8))) * run, trail = smoothstep(.05, .0, abs(f.x)) * step(0., f.y) * smoothstep(3.4, 0., f.y) * run;
    return o + vec3(f * head, head) + vec3(f.x * trail, 0., trail * .35);
  }
`;

// A small airliner seen from below, with a trail and blinking lights. p is measured from the plane, dir is where it is going.
const PLANE = /* glsl */ `
  float bar(vec2 p, vec2 a, vec2 b, float r0, float r1) { vec2 d = b - a; float h = clamp(dot(p - a, d) / dot(d, d), 0., 1.); return length(p - a - d * h) - mix(r0, r1, h); }
  vec3 plane(vec3 c, vec2 p, vec2 dir, float size, float t) {
    p = vec2(dot(p, dir), dot(p, vec2(-dir.y, dir.x))) / size; vec2 m = vec2(p.x, abs(p.y));
    float trail = smoothstep(.030 + .02 * -p.x, .0, abs(m.y - .05)) * step(p.x, -.2) * smoothstep(-3.4, -.3, p.x); c = mix(c, mix(vec3(.86, .72, .86), vec3(1.), uDay), trail * mix(.75, .22, uNightMix));
    float d = min(bar(m, vec2(.24, 0.), vec2(-.24, 0.), .034, .022), min(bar(m, vec2(.06, 0.), vec2(-.10, .27), .036, .014), bar(m, vec2(-.20, 0.), vec2(-.26, .10), .020, .010)));
    float edge = fwidth(d); c = mix(c, mix(mix(vec3(.20, .16, .40), vec3(.10, .10, .26), uNightMix), vec3(.96, .97, 1.), uDay), 1. - smoothstep(0., edge, d));
    float on = step(.62, fract(uTime * .9)); c = mix(c, p.y > 0. ? vec3(1., .30, .28) : vec3(.45, 1., .6), smoothstep(.055, .03, length(m - vec2(-.10, .27)))); return mix(c, vec3(1.), on * smoothstep(.07, .03, length(p + vec2(.25, 0.))));
  }
`;

// What is outside: sky, the lights of a city under dark hills, a town going down the slope, a big house, the trees of its garden and one close to the glass. They are
// flat sheets at different distances (blender/cozy-room/art_src/town.py), looked up where the line of sight meets them, so they move apart when the room turns.
export const streetFragment = /* glsl */ `
  ${GLOW_IO}
  uniform sampler2D uStreet, uStreetDay, uStreetMask; uniform float uRain, uSnow, uNightMix, uDay, uLow, uDawn; uniform vec4 uWindow;   // x0, x1, y0, y1
  ${COMMON}
  // place: x, y, width and height in the picture. area: x0, x1, y0, y1 in metres. The mask holds how solid a point is (0 to .5) and how much snow it catches (.5 to 1).
  vec4 sheet(vec4 place, vec4 area, vec2 q, float lamps) {
    vec2 uv = vec2((q.x - area.x) / (area.y - area.x), (area.w - q.y) / (area.w - area.z)); uv.x = abs(mod(uv.x + 1., 2.) - 1.);   // goes on mirrored to both sides
    uv = (place.xy + clamp(uv, vec2(.001, .003), vec2(.999, .997)) * place.zw) / vec2(2048., 4050.);
    float mask = texture(uStreetMask, uv, -.4).r * 2., solid = clamp(mask * 1.16 - .1, 0., 1.);
    vec3 c = texture(uStreet, uv, -.4).rgb; if (uDay > .001) c = mix(c, texture(uStreetDay, uv, -.4).rgb, uDay);
    float snow = smoothstep(.15, .75, mask - 1.) * uSnow, lit = smoothstep(.10, .34, c.r - c.b) * lamps;   // lamps behind the windows stay bright at night
    vec3 gold = mix(c * vec3(1.10, .92, .62), c * vec3(1.22, 1.04, .62) + vec3(.10, .05, 0.), smoothstep(.35, .8, luma(c)));   // low sun: warm lights, olive shadows
    vec3 rose = mix(c * vec3(1.20, 1.04, .92), vec3(1., .85, .74), .26 + .26 * smoothstep(.3, .8, luma(c)));   // morning: a little mist, pink from below
    c = mix(c, mix(gold, rose, uDawn), uDay * uLow);
    c = mix(c, vec3(luma(c)) * vec3(.92, .97, 1.12), uSnow * .10 * (1. - lit)); c = mix(c, mix(vec3(.93, .91, 1.), vec3(.97, .98, 1.), uDay) * (.84 + .24 * luma(c)), snow * .94);
    c *= mix(vec3(1.), mix(vec3(.44, .50, .76), vec3(.96, .90, .86), lit), uNightMix) * mix(vec3(1.), vec3(.82, .86, .93), uRain * .6 * (1. - lit)); return vec4(c, solid);
  }
  ${PLANE}
  ${DROPS}
  void main() {
    dissolve();
    vec3 d = vP - cameraPosition; vec2 v = d.xy / max(abs(d.z), .05); vec2 p = vP.xy;
    vec3 dr = uRain > .01 ? drops(p, uTime) * uRain : vec3(0.); v -= dr.xy * 1.1;
    vec2 q = p + v * 7.; float up = clamp((p.y + v.y * 9. - .57) / 2.9, 0., 1.);
    vec3 c = mix(mix(vec3(1., .63, .50), vec3(.80, .55, .66), smoothstep(0., .42, up)), vec3(.38, .52, .70), smoothstep(.34, .95, up)) * mix(vec3(1.), vec3(.22, .27, .50), uNightMix);
    c = mix(c, mix(mix(vec3(.87, .93, .94), vec3(.36, .64, .88), up), mix(mix(vec3(1., .86, .62), vec3(.72, .78, .76), up), mix(vec3(1., .78, .68), vec3(.66, .74, .90), up), uDawn), uLow), uDay);
    float n = vnoise(q * vec2(.5, 1.3) + vec2(uTime * .02, 0.)) * .65 + vnoise(q * vec2(1.3, 3.) + vec2(uTime * .03, 4.)) * .35;
    c = mix(c, mix(mix(vec3(.98, .66, .62), vec3(.20, .21, .44), uNightMix), vec3(1., .99, .97), uDay), smoothstep(.52, .64, n + .10 * max(uRain, uSnow)) * .6);
    c = mix(c, c * mix(vec3(.80, .80, .95), vec3(.72, .78, .84), uDay), uRain * .5);
    { float t = mod(uTime + 30., 67.) / 13.; if (t < 1.) c = plane(c, q - vec2(mix(-4.2, 4.2, t), 1.9 + t * .7), vec2(.996, .087), .30, t); }   // far off, now and then
    q = p + v * 9.; vec4 b = sheet(vec4(0., 0., 2048., 307.), vec4(-8., 6., -.98, 1.12), q, 1.);
    b.rgb *= 1. + smoothstep(.12, .40, b.r - b.b) * (1. - uDay) * (.5 * vnoise(q * 26. + vec2(uTime * .9, -uTime * .5)) - .2 + .45 * uNightMix); c = mix(c, b.rgb, b.a);   // the city twinkles
    c = mix(c, mix(vec3(.52, .47, .60) * mix(1., .34, uNightMix), vec3(.84, .88, .90), uDay), (.10 + .45 * max(uRain, uSnow)) * smoothstep(1.1, .1, q.y));   // mist over the plain
    b = sheet(vec4(0., 315., 2048., 632.), vec4(-5.6, 4.6, -2.12, 1.03), p + v * 6.5, 1.); c = mix(c, b.rgb, b.a);
    b = sheet(vec4(0., 955., 2048., 1011.), vec4(-4.4, 3.4, -1.1, 2.75), p + v * 4.2, 1.); c = mix(c, b.rgb, b.a);
    float gust = .55 + .45 * sin(uTime * .23) + .5 * max(uRain, uSnow * .6);
    float snow = 0., rain = 0.;
    for (int i = 0; i < 4; i++) {
      float z = float(i), s = 3.2 + z * 1.7; vec2 w = p + v * (3.4 - z);
      if (uSnow > .01) { vec2 g = w * s * 1.5 + vec2(sin(uTime * .5 + z * 2. + w.y * 1.4) * .5, uTime * (1.15 - z * .10)); vec2 k = floor(g), f = fract(g) - .5 - (vec2(hash(k + z), hash(k + 5. + z)) - .5) * .6; snow = max(snow, step(.55, hash(k + 11. * z)) * smoothstep(.0, -.06, length(f) - .07 - .09 * hash(k + 17. * z))); }
      if (uRain > .01) { vec2 g = vec2(w.x * s * 4. + w.y * .9, w.y * .75 * s * .5 + uTime * (6.5 - z)); g.y += hash(vec2(floor(g.x), z)) * 9.; vec2 k = floor(g), f = fract(g); rain += step(.62, hash(k + z * 3.)) * smoothstep(.11, .03, abs(f.x - .5)) * smoothstep(0., .25, f.y) * smoothstep(1., .55, f.y) * (.5 - z * .07); }
      if (i < 2) {   // the trees stand in the falling snow. Boughs swing slowly, and the leaves on them flutter
        c = mix(c, vec3(.92, .94, 1.) * mix(1., .6, uNightMix), snow * uSnow); snow = 0.; rain *= .6;
        q = p + v * (i == 0 ? 3. : 1.8); float free = i == 0 ? clamp((q.y + .55) * .7, 0., 1.2) : clamp(.15 + abs(q.x + 1.2) * .8 + q.y * .2, 0., 1.3);
        q += free * gust * (vec2(.012, .005) * sin(uTime * vec2(.8, 1.1) + z * 2. + q.x * vec2(1.6, 2.3) + q.y) + .008 * (vec2(vnoise(q * 5. + uTime * 1.1), vnoise(q * 5. + 9. - uTime * 1.2)) - .5));
        if (i == 0) { if (q.y < -.5) q.y = -.72 + abs(mod(-.5 - q.y, .44) - .22); b = sheet(vec4(0., 1974., 2048., 976.), vec4(-3.5, 2.9, -.75, 2.30), q, 0.); }   // looking down, the bushes go on
        else { b = sheet(vec4(0., 2958., 1024., 1092.), vec4(-2.75, .25, -.30, 2.90), q, 0.); b.a *= step(q.x, .24); }   // only on the left
        c = mix(c, b.rgb, b.a);
      }
    }
    c = mix(c, vec3(.96, .97, 1.) * mix(1., .72, uNightMix), snow * uSnow); c += vec3(.62, .70, 1.) * rain * uRain * .55;
    c += dr.z * vec3(.16, .17, .24);
    // snow that settled against the pane
    float pile = uWindow.z + .062 + .030 * vnoise(vec2(p.x * 6., 1.)) + .012 * vnoise(vec2(p.x * 21., 3.)); c = mix(c, mix(vec3(.93, .95, 1.), vec3(.62, .66, .92), smoothstep(pile, uWindow.z, p.y)) * mix(1., .7, uNightMix), step(p.y, pile) * uSnow);
    gColor = vec4(c, .58); gData = vec4(.5, .5, uSeed, 0.);
  }
`;

// Straight up through the roof window: stars, a moon and drifting cloud, with the weather on the glass.
export const skyFragment = /* glsl */ `
  ${GLOW_IO}
  uniform float uRain, uSnow, uNightMix, uDay, uLow, uDawn;
  ${COMMON}
  ${DROPS}
  ${PLANE}
  void main() {
    dissolve();
    vec3 d = vP - cameraPosition; vec2 v = d.xz / max(abs(d.y), .05); vec2 p = vP.xz;
    vec3 dr = uRain > .01 ? drops(vec2(p.y, -p.x) * .8, uTime) * uRain : vec3(0.); v -= dr.yx * vec2(-1., 1.) * .8;
    vec2 q = p + v * 6.;
    vec3 c = mix(mix(vec3(.33, .25, .60), vec3(.62, .38, .68), smoothstep(-1., -7., q.y)), mix(vec3(.05, .07, .22), vec3(.12, .13, .36), smoothstep(-1., -7., q.y)), uNightMix);
    c = mix(c, mix(mix(vec3(.22, .52, .86), vec3(.60, .82, .95), smoothstep(-1., -7., q.y)), mix(mix(vec3(.84, .80, .66), vec3(1., .82, .56), smoothstep(-1., -7., q.y)), mix(vec3(.62, .70, .92), vec3(1., .80, .74), smoothstep(-1., -7., q.y)), uDawn), uLow) * (1. - .22 * uRain), uDay);
    float clear = (1. - .75 * max(uRain, uSnow * .7)) * (1. - uDay);
    for (int i = 0; i < 2; i++) {
      float s = i == 0 ? 2.3 : 4.1; vec2 g = q * s + float(i) * 17., k = floor(g), f = g - k - .5 - (vec2(hash(k + 2.), hash(k + 8.)) - .5) * .6; float h = hash(k + 21.), r = .05 + .10 * h * h;
      float star = max(smoothstep(r, r * .4, length(f)), smoothstep(.020, .0, min(abs(f.x), abs(f.y))) * smoothstep(r * 2.6, 0., length(f)) * step(.8, h));
      c += vec3(1., .96, .86) * star * step(.45, hash(k + 5.)) * (.65 + .35 * sin(uTime * (1. + h * 2.) + h * 40.)) * mix(.55, 1., uNightMix) * clear;
    }
    vec2 m = q - vec2(.70, -4.0); float disc = smoothstep(.60, .575, length(m)); float dust = smoothstep(.45, .62, vnoise(m * 4.5 + 3.)) * .10 + smoothstep(.1, .62, length(m - vec2(-.22, .16))) * .08;
    c += vec3(.55, .50, .62) * exp(-max(length(m) - .55, 0.) * 1.9) * .42 * (1. - .4 * uRain) * (1. - uDay); c = mix(c, mix(vec3(1., .96, .84) * (1. - dust), c + .34 * (1. - dust * 3.), uDay), disc * (1. - .2 * uRain));
    float n = vnoise(q * vec2(.42, .8) + vec2(uTime * .035, 0.)) * .65 + vnoise(q * vec2(1.1, 2.) + vec2(uTime * .06, 4.)) * .35; float cloud = smoothstep(.50, .62, n + .16 * max(uRain, uSnow)) * .72;
    { float t = mod(uTime + 4., 43.) / 10.; if (t < 1.) c = plane(c, q - mix(vec2(-4.4, -1.7), vec2(4.6, -5.6), t), vec2(.917, -.398), 1., t); }   // crosses the moon on its way
    c = mix(c, mix(mix(vec3(.55, .40, .70), vec3(.17, .18, .40), uNightMix), vec3(.97, .97, 1.) * (1. - .28 * uRain), uDay) * (1. + .22 * smoothstep(.60, .74, n)), cloud * (1. - .8 * disc));
    if (uSnow > .01) {
      float fl = 0.; for (int i = 0; i < 3; i++) { float z = float(i); vec2 g = (p + v * (.5 + z)) * (5.5 - z) + vec2(uTime * .22 + sin(uTime * .4 + z) * .4, -uTime * (.5 - .1 * z)), k = floor(g), f = fract(g) - .5 - (vec2(hash(k + z), hash(k + 5. + z)) - .5) * .5; fl = max(fl, step(.5, hash(k + 11. * z)) * smoothstep(0., -.05, length(f) - .05 - .08 * hash(k + 17. * z))); }
      c = mix(c, vec3(.96, .97, 1.) * mix(1., .75, uNightMix), fl * uSnow);
      // snow rests on the low side of each pane, with a thin rim around the rest
      vec2 e = abs(fract(vUv * 2.) - .5); float n2 = vnoise(p * 9.) + .35 * vnoise(p * 31.); float pile = max(fract(vUv.x * 2.) - .86 + .14 * n2, max(max(e.x, e.y) - .475, (e.x + e.y) - .87) + .035 * n2);
      c = mix(c, mix(vec3(.80, .83, 1.), vec3(.97, .98, 1.), smoothstep(.0, .10, pile)) * mix(1., .66, uNightMix), smoothstep(.0, .012, pile) * uSnow);
    }
    c += dr.z * vec3(.20, .21, .28);
    gColor = vec4(c, .58); gData = vec4(.5, .5, uSeed, 0.);
  }
`;

export const tvFragment = /* glsl */ `
  ${GLOW_IO}
  uniform sampler2D uScreen;
  void main() {
    dissolve();
    vec2 m = vUv - .5; float shift = .0016 + .003 * dot(m, m);
    vec3 c = vec3(texture(uScreen, vUv - vec2(shift, 0.)).r, texture(uScreen, vUv).g, texture(uScreen, vUv + vec2(shift, 0.)).b);
    float far = smoothstep(.35, 1.2, length(fwidth(vUv)) * 196.); c *= mix(.86 + .14 * sin(vUv.y * 196. * 6.2832), 1., far);   // scan lines, only where there is room for them
    c *= 1.12 - dot(m, m) * .8 + .035 * smoothstep(.12, 0., abs(fract(vUv.y - uTime * .11) - .5)); vec2 e = smoothstep(.5, .47, abs(m)); c *= e.x * e.y;
    gColor = vec4(c, .58); gData = vec4(normalize(vN).xy * .5 + .5, uSeed, 0.);
  }
`;

export const mirrorFragment = /* glsl */ `
  ${GLOW_IO}
  uniform sampler2D tSeen, tDrawn; uniform vec4 uPane;
  void main() {
    dissolve();
    vec2 p = (vP.xy - uPane.xy) / uPane.zw; vec4 seen = texture(tSeen, p);
    float across = p.x * .36 + p.y * 1.06, shine = smoothstep(.012, 0., abs(across - .92) - .040) * .10 + smoothstep(.006, 0., abs(across - 1.02) - .010) * .10;   // two flat streaks of light, as on any drawn mirror
    vec3 c = mix(seen.rgb, vec3(.60, .70, .98), .10); c += (1. - c) * shine;
    gColor = vec4(c, min(seen.a, .95)); gData = texture(tDrawn, p);
  }
`;

export const screenFragment = /* glsl */ `
  ${GLOW_IO}
  uniform sampler2D uScreen;
  void main() {
    dissolve();
    vec2 m = vUv - .5; float on = texture(uScreen, vUv).r * (1. - dot(m, m) * .32); on *= .95 + .05 * sin(vUv.y * 342. * 3.1416);
    gColor = vec4(mix(vec3(.10, .11, .14), mix(vec3(.05, .07, .13), vec3(.88, .95, 1.), on), uOn), .58); gData = vec4(normalize(vN).xy * .5 + .5, uSeed, 0.);
  }
`;

export const globeFragment = /* glsl */ `
  ${GLOW_IO}
  uniform sampler2D uMap; uniform vec3 uOwn[6], uLight[6]; uniform vec3 uLampPos; uniform float uFocused, uNightMix, uDay, uLow, uDawn;
  ${COMMON}
  void main() {
    vec3 n = normalize(vWN), l = normalize(uLampPos - vP), e = normalize(cameraPosition - vP);
    float key = max(0., dot(n, l) * .75 + .25), front = max(0., dot(n, e));
    vec3 light = mix(vec3(.20, .22, .42), mix(vec3(.78, .74, .68), mix(vec3(.86, .62, .38), vec3(.80, .66, .64), uDawn), uLow), uDay) * (.6 + .4 * n.y) + uOwn[2] * key * .95 + uLight[3] * front * .35 + vec3(.62, .60, .66) * front * uFocused;
    vec3 c = toLinear(texture(uMap, vec2(vUv.x, 1. - vUv.y)).rgb) * light; c = c * (1. + c * .12) / (1. + c * .32);
    float t = 1. - exp(-luma(light) * 1.5); gColor = vec4(toSRGB(c), min(t, .95)); gData = vec4(normalize(vN).xy * .5 + .5, uSeed, 0.);
  }
`;

export const pinVertex = /* glsl */ `
  uniform float uPick; out float vPick; out vec3 vN; out vec3 vL;
  void main() {
    vPick = abs(float(gl_InstanceID) - uPick) < .5 ? 1. : 0.; vL = position; vec3 p = position * mix(1., 1.9, vPick);
    vN = normalize(normalMatrix * mat3(instanceMatrix) * normal); gl_Position = projectionMatrix * modelViewMatrix * instanceMatrix * vec4(p, 1.);
  }
`;
export const pinFragment = /* glsl */ `
  layout(location = 0) out vec4 gColor; layout(location = 1) out vec4 gData;
  in float vPick; in vec3 vN; in vec3 vL;
  void main() { vec3 n = normalize(vN); vec3 c = mix(vec3(1., .20, .30), vec3(1., .85, .25), vPick) * (.72 + .28 * n.y); if (n.x < -.3 && n.y > .45) c = vec3(1.); gColor = vec4(c, .58); gData = vec4(n.xy * .5 + .5, .93 - .08 * vPick, 0.); }
`;

// Steam over the mug, printed as dots.
export const steamFragment = /* glsl */ `
  ${GLOW_IO}
  ${SCREEN_DOTS}
  ${GRAIN}
  void main() {
    vec2 p = vec2(vUv.x - .5, vUv.y); float bend = (grain(vec2(1.7, p.y * 3. - uTime * 1.1)) - .5) * .7 * p.y;
    float w = mix(.07, .24, p.y); float a = smoothstep(w, w * .2, abs(p.x + bend)) * smoothstep(0., .12, p.y) * smoothstep(1., .35, p.y) * grain(vec2(p.x * 4., p.y * 5. - uTime * 1.6)) * 1.5;
    if (screened(a * uFade)) discard;
    gColor = vec4(.96, .92, 1., .58); gData = vec4(.5, .5, 1., 0.);
  }
`;

// Little drawings cut out of paper: z's, music notes, hearts and the pigeon.
export const cutoutFragment = /* glsl */ `
  ${GLOW_IO}
  uniform sampler2D uMap; uniform vec2 uCell; uniform vec3 uTint;   // uCell: where the drawing starts and how wide it is
  void main() {
    dissolve();
    vec4 c = texture(uMap, vec2(uCell.x + vUv.x * uCell.y, vUv.y)); if (c.a < .5) discard;
    gColor = vec4(c.rgb / c.a * uTint, .58); gData = vec4(.5, .5, uSeed, 0.);
  }
`;

export const printVertex = /* glsl */ `
  out vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }
`;

// Light around lamps, gathered once per camera move at an eighth of the resolution.
export const haloFragment = /* glsl */ `
  layout(location = 0) out vec4 outColor;
  in vec2 vUv;
  uniform sampler2D tColor; uniform vec2 uRes; uniform float uDpr, uFocus, uReach, uClose;
  void main() {
    vec3 halo = vec3(0.); float R = uReach / uFocus * uDpr;
    for (int i = 0; i < 16; i++) { float a = float(i) * 2.4, q = sqrt((float(i) + .5) / 16.) * R; vec4 h = texture(tColor, vUv + vec2(cos(a), sin(a)) * q / uRes); halo += step(.985, h.a) * h.rgb;
      if (uClose > 0.) { h = texture(tColor, vUv + vec2(cos(a), sin(a)) * q * .24 / uRes); halo += step(.985, h.a) * h.rgb * uClose; } }      // a second, closer ring, or small lamps would hardly glow
    outColor = vec4(halo / 16., 1.);
  }
`;

export const printFragment = /* glsl */ `
  layout(location = 0) out vec4 outColor;
  in vec2 vUv;
  uniform sampler2D tColor, tData, tDepth;
  uniform vec3 uDots[2]; uniform vec2 uRes, uCentre; uniform float uDpr, uNear, uFar, uFocus, uNightMix, uComic, uFrame, uGlow, uReveal;
  uniform sampler2D tHalo;
  ${COMMON}
  ${GRAIN}
  float dist(vec2 p) { float z = texture(tDepth, p).r; return uNear * uFar / (uFar - z * (uFar - uNear)); }
  float edge(vec2 p, vec2 o, float d0) {
    vec4 a = texture(tData, p + o), b = texture(tData, p - o), c = texture(tData, p + vec2(-o.y, o.x)), d = texture(tData, p - vec2(-o.y, o.x));
    if (max(max(a.b, b.b), max(c.b, d.b)) > .985) return 0.;           // racket strings etc.
    float da = dist(p + o), db = dist(p - o), dc = dist(p + vec2(-o.y, o.x)), dd = dist(p - vec2(-o.y, o.x));
    float n = length(a.rg - b.rg) + length(c.rg - d.rg);
    float id = max(abs(a.b - b.b), abs(c.b - d.b));
    // second difference: flat floors seen at an angle do not count as an edge
    float z = (abs(da + db - 2. * d0) + abs(dc + dd - 2. * d0)) / d0;
    return max(max(smoothstep(.30, .75, n) * .6, smoothstep(.002, .02, id) * .75), smoothstep(.012, .05, z));
  }
  // Behind the room the page shows through. Only a cloud of printed dots is added there.
  vec4 backdrop(vec2 p) {
    float cell = clamp(uRes.x / uDpr / 58., 11., 22.) * uDpr; mat2 r = mat2(.866, .5, -.5, .866); vec2 g = r * (p * uRes) / cell, f = fract(g) - .5, cc = (transpose(r) * ((floor(g) + .5) * cell)) / uRes;
    vec2 q = (cc - uCentre) * vec2(uRes.x / uRes.y, 1.); float s = clamp(1.02 - length(q * vec2(.92, 1.05)) * 1.25 + (grain(cc * 5.) - .5) * .25, 0., 1.) * .62; s *= mix(1., smoothstep(.24, .46, cc.x), smoothstep(.5, .6, uCentre.x)) * mix(smoothstep(.80, .60, cc.y), 1., smoothstep(.5, .6, uCentre.x));   // keep clear of the name
    float d = (1. - smoothstep(s - .05, s + .05, length(f))) * step(.02, s); return vec4(mix(uDots[0], uDots[1], clamp(cc.y, 0., 1.)) * mix(1., .55, uNightMix), 1.) * d * .42 * uComic;
  }
  // While the page opens, the room is printed onto it in dots that grow from the lower left to the upper right.
  float printed(vec2 p) {
    float cell = 15. * uDpr; mat2 r = mat2(.866, .5, -.5, .866); vec2 g = r * (p * uRes) / cell, cc = (transpose(r) * ((floor(g) + .5) * cell)) / uRes, q = (cc - uCentre) * vec2(uRes.x / uRes.y, 1.);
    float s = clamp((uReveal * 1.6 - clamp(dot(q, vec2(.62, .45)) + .5, 0., 1.)) / .6, 0., 1.) * .78; return (1. - smoothstep(s - .05, s + .02, length(fract(g) - .5))) * step(.02, s);
  }
  void main() {
    float show = uReveal < 1. ? printed(vUv) : 1.; if (show <= 0.) { outColor = vec4(0.); return; }
    vec2 px = 1. / uRes; vec2 frag = vUv * uRes / uDpr;            // frag is in CSS pixels
    float d0 = dist(vUv); bool sky = d0 > uFar * .98;
    vec4 base = texture(tColor, vUv), back = sky ? backdrop(vUv) : vec4(0.); vec3 plain = sky ? back.rgb : base.rgb; float alpha = sky ? back.a : 1.;
    if (uComic < .01) { outColor = vec4(plain, alpha) * show; return; }
    if (sky) {   // empty page with nothing drawn nearby: only the dots
      vec2 e = 6. * uDpr * px; float far = uFar * .98;
      if (dist(vUv + e) > far && dist(vUv - e) > far && dist(vUv + vec2(e.x, -e.y)) > far && dist(vUv + vec2(-e.x, e.y)) > far && luma(texture(tHalo, vUv).rgb) < .002) { outColor = back * show; return; }
    }

    // Colour plates slip apart away from the focal plane: this replaces lens blur.
    float slip = (.55 + 3.4 * smoothstep(.10, .75, abs(d0 - uFocus) / uFocus)) * uDpr; if (sky) slip = 1.5 * uDpr; if (base.a > .957) slip = 0.;   // lamps stay whole, or thin ones like the neon lose their colour
    vec2 off = vec2(.92, .38) * slip * px; vec3 c = plain;
    vec2 pr = vUv + off, pb = vUv - off; float zr = dist(pr), zb = dist(pb);
    if (zr < uFar * .98) { c.r = texture(tColor, pr).r; if (sky) alpha = max(alpha, .75); }
    if (zb < uFar * .98) { c.b = texture(tColor, pb).b; if (sky) alpha = max(alpha, .75); }

    vec4 data = texture(tData, vUv);
    if (!sky) {
      // Ben-Day dots: lighter dots grow in the lights, sized by the tone at each dot's centre
      float cell = 6. * uDpr; mat2 r = mat2(.819, .574, -.574, .819); vec2 g = r * (vUv * uRes) / cell; vec2 f = fract(g) - .5;
      vec2 cuv = (transpose(r) * ((floor(g) + .5) * cell)) / uRes; float t = mix(base.a, texture(tColor, cuv).a, .8);
      float lit = smoothstep(.62, .93, t) * (1. - step(.965, t)); float s1 = lit * .5;
      float dotL = (1. - smoothstep(s1 - .10, s1 + .10, length(f))) * step(.03, lit);
      c = mix(c, 1. - (1. - c) * (1. - vec3(.30, .23, .13)), dotL * .65);
      float shade = smoothstep(.34, .12, t); float s2 = shade * .42; float dotD = (1. - smoothstep(s2 - .10, s2 + .10, length(f))) * step(.03, shade);
      c = mix(c, c * vec3(.70, .60, .90), dotD * .42 * (1. - uNightMix * .3));
      c = mix(c, c * vec3(.42, .34, .62), data.a * .62);
    }

    // Light sources bleed into the page as printed dots rather than a soft bloom
    if (base.a < .957) {
      vec3 halo = texture(tHalo, vUv).rgb * uGlow; halo /= 1. + luma(halo) * .8;   // small bulbs glow too, without the big shade taking over
      float hl = luma(halo); mat2 r = mat2(.819, .574, -.574, .819); vec2 f = fract(r * frag / 6.) - .5; float s = clamp(sqrt(hl * 3.), 0., 1.) * .62;
      float d = (1. - smoothstep(s - .1, s + .1, length(f))) * step(.004, hl); vec3 hue = halo / max(max(halo.r, max(halo.g, halo.b)), .001); hue = mix(vec3(luma(hue)), hue, 1.35);
      vec3 add = clamp(hue, 0., 1.) * (d * .34 + min(hl * 1.5, .40)) * mix(.85, 1.05, uNightMix);
      float tint = min(hl * 2.6, .5) * (sky ? 0. : 1.); c = mix(c, c * hue * 1.15 + hue * .10, tint);   // the wall behind takes on the colour of the light
      c = 1. - (1. - c) * (1. - add); alpha = max(alpha, luma(add));
    }

    else c = clamp(mix(vec3(luma(c)), c, 1.3) * 1.06, 0., 1.);   // the lamps themselves

    // Ink: hand-wobbled, uneven, redrawn a few times a second ("on twos")
    vec2 w = vec2(grain(frag * .045 + uFrame * 7.3), grain(frag * .045 + 40. + uFrame * 5.1)) - .5; vec2 p = vUv + w * 2.2 * uDpr * px;
    float width = mix(.55, 1.25, grain(frag * .02 + 9.)) * uDpr; float e = edge(p, vec2(width, 0.) * px, dist(p));
    e *= mix(.55, 1., grain(frag * .06 + uFrame * 3.)); if (base.a > .957) e *= .3;   // light swallows the ink line
    float far = smoothstep(uFocus * 1.9, uFocus * .7, d0);
    vec3 ink = mix(vec3(.13, .06, .20), vec3(.05, .03, .14), uNightMix); e = clamp(e, 0., 1.) * (sky ? .86 : mix(.45, .86, far)); c = mix(c, ink, e); alpha = max(alpha, e);

    c *= 1. + (hash(floor(frag * 1.5)) - .5) * .045;                    // paper grain
    outColor = vec4(mix(plain, c, uComic), alpha) * show;
  }
`;
