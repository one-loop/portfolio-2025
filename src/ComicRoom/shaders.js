// Pass 1 draws lit colour plus a G-buffer. Pass 2 "prints" it like a comic page.
// Colours are handled by hand (textures sampled raw), because the homepage scene
// switches THREE.ColorManagement off globally.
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

export const roomVertex = /* glsl */ `
  in vec2 uv1; uniform float uGrow;
  out vec2 vUv; out float vId; out vec3 vN; out vec3 vWN; out vec3 vP;
  void main() {
    vUv = uv; vId = uv1.x; vN = normalize(normalMatrix * normal); vWN = normal; vP = position;
    gl_Position = projectionMatrix * modelViewMatrix * vec4(position + normal * uGrow, 1.);
  }
`;

export const roomFragment = /* glsl */ `
  layout(location = 0) out vec4 gColor;  // rgb: sRGB colour, a: light level 0..1
  layout(location = 1) out vec4 gData;   // rg: view normal, b: object id, a: hatching
  in vec2 vUv; in float vId; in vec3 vN; in vec3 vWN; in vec3 vP;
  uniform sampler2D uAlbedo, uDay, uNight, uLamps;
  uniform float uNightMix, uComic; uniform vec3 uLampOn, uGainA, uGainB, uLampA, uLampB, uLampC; uniform vec2 uLampGain;
  ${COMMON}
  ${GRAIN}
  ${DISSOLVE}
  vec3 decode(vec3 c) { return c * c * 4.; }
  float lines(float x, float w) { float d = abs(fract(x) - .5); float a = fwidth(x) * .8; return 1. - smoothstep(w * .5 - a, w * .5 + a, d); }
  void main() {
    dissolve();
    vec3 albedo = toLinear(texture(uAlbedo, vUv).rgb);
    vec3 day = decode(texture(uDay, vUv).rgb), night = decode(texture(uNight, vUv).rgb), lamps = decode(texture(uLamps, vUv).rgb);
    vec3 light = mix(day * uGainA, night * uGainB, uNightMix);
    float k = mix(uLampGain.x, uLampGain.y, uNightMix);
    light += (lamps.r * uLampOn.x * uLampA + lamps.g * uLampOn.y * uLampB + lamps.b * uLampOn.z * uLampC) * k;

    // surface-anchored 2D coordinates, so brush marks and hatching stick to objects
    vec3 an = abs(vWN); vec2 q = an.y > max(an.x, an.z) ? vP.xz : (an.x > an.z ? vP.zy : vP.xy);
    light *= mix(1., clamp(pow(max(luma(light), .001) / .55, .38), .45, 1.5), .85);   // deepen shadows, push lights
    float tone = 1. - exp(-luma(light) * mix(1.5, 2.3, uNightMix));
    // light falls off in brushy steps instead of a smooth gradient
    float brush = grain(q * vec2(9., 26.)) * .6 + grain(q * vec2(31., 70.)) * .4 - .5;
    float stepped = clamp((floor(tone * 6. + brush * .9) + .5) / 6., .04, 1.);
    float t2 = mix(tone, mix(tone, stepped, .62), uComic);
    light *= t2 / max(tone, .02);
    // shadows drift to violet, lights to warm
    vec3 graded = light * mix(vec3(.90, .84, 1.22), vec3(1.06, 1.01, .92), smoothstep(.1, .6, t2));
    light = mix(light, graded, uComic);
    vec3 c = albedo * light; float l = luma(c); c = max(mix(vec3(l), c, 1. + .16 * uComic), 0.);
    c = c * (1. + c * .12) / (1. + c * .32);

    // hatching: world-anchored strokes that keep a steady width on screen
    float px = max(length(fwidth(q)), 1e-5); float lod = log2(1. / (px * 9.)); float f0 = exp2(floor(lod)); float bl = fract(lod);
    vec2 h = q + (grain(q * 7.) - .5) * .02; float dark = smoothstep(.40, .06, t2 + brush * .10);
    float a1 = mix(lines((h.x + h.y) * f0, dark * .5), lines((h.x + h.y) * f0 * 2., dark * .5), bl);
    float deep = smoothstep(.17, .02, t2); float a2 = mix(lines((h.x - h.y) * f0, deep * .45), lines((h.x - h.y) * f0 * 2., deep * .45), bl);
    gColor = vec4(toSRGB(c), min(t2, .95));
    gData = vec4(normalize(vN).xy * .5 + .5, vId, max(a1 * step(.02, dark), a2 * step(.02, deep)));
  }
`;

export const glowFragment = /* glsl */ `
  layout(location = 0) out vec4 gColor; layout(location = 1) out vec4 gData;
  in vec2 vUv; in float vId; in vec3 vN; in vec3 vWN; in vec3 vP;
  uniform sampler2D uMapA, uMapB; uniform float uMix, uOn, uUseMap, uSeed, uGlow, uParallax; uniform vec3 uColor, uOff;
  ${DISSOLVE}
  void main() {
    dissolve();
    vec2 uv = vUv;
    if (uParallax > 0.) { vec3 v = normalize(vP - cameraPosition); uv = clamp((uv - .5) * .74 + .5 + vec2(v.x, -v.y) / max(abs(v.z), .25) * uParallax, 0., 1.); }
    vec3 c = uUseMap > .5 ? mix(texture(uMapA, uv).rgb, texture(uMapB, uv).rgb, uMix) : mix(uColor, vec3(1., .97, .86), pow(abs(normalize(vN).z), 3.) * .75);   // lamps are hottest in the middle
    gColor = vec4(mix(uOff, c, uOn), uGlow > .5 && uOn > .5 ? 1. : .58); gData = vec4(normalize(vN).xy * .5 + .5, uSeed, 0.);
  }
`;

export const printVertex = /* glsl */ `
  out vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }
`;

// Light around lamps, gathered once per camera move at an eighth of the resolution.
export const haloFragment = /* glsl */ `
  layout(location = 0) out vec4 outColor;
  in vec2 vUv;
  uniform sampler2D tColor; uniform vec2 uRes; uniform float uDpr, uFocus;
  void main() {
    vec3 halo = vec3(0.); float R = 260. / uFocus * uDpr;
    for (int i = 0; i < 16; i++) { float a = float(i) * 2.4, q = sqrt((float(i) + .5) / 16.) * R; vec4 h = texture(tColor, vUv + vec2(cos(a), sin(a)) * q / uRes); halo += step(.985, h.a) * h.rgb; }
    outColor = vec4(halo / 16., 1.);
  }
`;

export const printFragment = /* glsl */ `
  layout(location = 0) out vec4 outColor;
  in vec2 vUv;
  uniform sampler2D tColor, tData, tDepth;
  uniform vec3 uSky[6]; uniform vec2 uRes; uniform float uDpr, uNear, uFar, uFocus, uNightMix, uComic, uFrame;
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
  vec3 backdrop(vec2 p) {
    float asp = uRes.x / uRes.y; float t = p.y;
    vec3 day = mix(uSky[0], uSky[1], smoothstep(.25, .95, t));
    vec3 night = mix(uSky[3], uSky[4], smoothstep(0., .75, t));
    vec3 c = mix(day, night, uNightMix);
    float cell = 26. * uDpr; mat2 r = mat2(.866, .5, -.5, .866); vec2 g = r * (p * uRes) / cell; vec2 f = fract(g) - .5;
    vec2 cc = (transpose(r) * ((floor(g) + .5) * cell)) / uRes; float s = clamp(1.05 - cc.y * 1.5 + (grain(cc * 3.) - .5) * .35, 0., 1.) * .62;
    float d = 1. - smoothstep(s - .05, s + .05, length(f)); vec3 dc = mix(uSky[2], uSky[5], uNightMix);
    return mix(c, dc, d * mix(.30, .55, uComic) * step(.02, s));
  }
  void main() {
    vec2 px = 1. / uRes; vec2 frag = vUv * uRes / uDpr;            // frag is in CSS pixels
    float d0 = dist(vUv); bool sky = d0 > uFar * .98;
    vec4 base = texture(tColor, vUv); vec3 plain = sky ? backdrop(vUv) : base.rgb;
    if (uComic < .01) { outColor = vec4(plain, 1.); return; }

    // Colour plates slip apart away from the focal plane: this replaces lens blur.
    float slip = (.55 + 3.4 * smoothstep(.10, .75, abs(d0 - uFocus) / uFocus)) * uDpr; if (sky) slip = 1.5 * uDpr;
    vec2 off = vec2(.92, .38) * slip * px; vec3 c = plain;
    vec2 pr = vUv + off, pb = vUv - off; float zr = dist(pr), zb = dist(pb);
    c.r = zr > uFar * .98 ? backdrop(pr).r : texture(tColor, pr).r; c.b = zb > uFar * .98 ? backdrop(pb).b : texture(tColor, pb).b;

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
    if (base.a < .98) {
      vec3 halo = texture(tHalo, vUv).rgb;
      float hl = luma(halo); mat2 r = mat2(.819, .574, -.574, .819); vec2 f = fract(r * frag / 6.) - .5; float s = clamp(sqrt(hl * 3.), 0., 1.) * .62;
      float d = (1. - smoothstep(s - .1, s + .1, length(f))) * step(.004, hl); vec3 hc = halo / max(hl, .001) * .55;
      c = 1. - (1. - c) * (1. - clamp(hc, 0., 1.) * (d * .45 + min(hl * 1.6, .35)) * mix(.45, 1., uNightMix));
    }

    // Ink: hand-wobbled, uneven, redrawn a few times a second ("on twos")
    vec2 w = vec2(grain(frag * .045 + uFrame * 7.3), grain(frag * .045 + 40. + uFrame * 5.1)) - .5; vec2 p = vUv + w * 2.2 * uDpr * px;
    float width = mix(.55, 1.25, grain(frag * .02 + 9.)) * uDpr; float e = edge(p, vec2(width, 0.) * px, dist(p));
    e *= mix(.55, 1., grain(frag * .06 + uFrame * 3.)); float far = smoothstep(uFocus * 1.9, uFocus * .7, d0);
    vec3 ink = mix(vec3(.13, .06, .20), vec3(.05, .03, .14), uNightMix); c = mix(c, ink, clamp(e, 0., 1.) * mix(.45, .86, far));

    c *= 1. + (hash(floor(frag * 1.5)) - .5) * .045;                    // paper grain
    vec2 v = vUv - .5; c *= 1. - dot(v, v) * .28;
    outColor = vec4(mix(plain, c, uComic), 1.);
  }
`;
