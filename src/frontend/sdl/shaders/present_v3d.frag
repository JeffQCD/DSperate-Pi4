#version 450
// The present's common cases on a TV for Broadcom's V3D (Raspberry Pi 4; gpu_present.cpp Impl::v3d), whose fragment
// cost is its instruction count: at 1080p present.frag cost it as much as the 3D scene. The same picture (a step of 8
// bits either way): blended seams, and the 3D merge at the layer's scale of a frame that is live, unscrolled and at full
// brightness. Everything else stays present.frag's.
layout(location = 0) noperspective in vec2 v;   // the pixel's centre, in texels of the source
layout(location = 0) out vec4 dst;
layout(std430, binding = 1) readonly buffer Src { uint src[]; };
layout(binding = 4) uniform sampler2DArray frame;
layout(binding = 6) uniform usampler2D layer3d;
layout(binding = 7) uniform sampler2D merged;
layout(push_constant) uniform P { ivec4 rect; uvec4 a; uvec4 b; vec4 s; } pc;
// 0: seams over a screen (b.y: its layer of `frame`), 1: seams over the merged picture; s.xy: texels a panel pixel,
// s.zw: 1 / the source's size, b.zw: panel pixels a texel (floats). 2: the merge, 3: the screen as it is, both by the
// nearest texel; s.xy: DS pixels a panel pixel, s.z: the layer's texels a DS pixel, b.y: the words' place in `src`,
// b.z: the screen's.
layout(constant_id = 0) const uint KIND = 0u;

void main() {
  if (KIND < 2u) {
    // seam_px / seam_merged: the texel under the pixel's first corner, and past its edge the next one by the part of
    // the pixel that lies there; the sampler weighs the two.
    vec2 a = v - pc.s.xy * 0.5, f = floor(a);
    vec2 w = clamp((a - f - 1.0) * uintBitsToFloat(pc.b.zw) + 1.0, 0.0, 1.0);
    vec2 t = (f + 0.5 + w) * pc.s.zw;
    dst = KIND == 0u ? texture(frame, vec3(t, uintBitsToFloat(pc.b.y))) : texture(merged, t);
    return;
  }
  ivec2 q = ivec2(v);
  uint at = uint(q.y * 256 + q.x);
  if (KIND == 3u) { dst = unpackUnorm4x8(src[pc.b.z + at]).bgra; return; }
  // merge_texel: the three reads at once, then min((T * ka + C * kb + round) >> shift, 63).
  uvec4 p = texelFetch(layer3d, ivec2(v * pc.s.z), 0);
  uint w = src[pc.b.y + at], s = src[pc.b.z + at];
  uint a3 = p.a & 31u, op = (w >> 28) & 3u;
  vec3 c6 = vec3(p.rgb);
  if (op != 3u) {
    bool by = op == 2u;
    vec3 c = vec3(uvec3(w, w >> 6, w >> 12) & 63u);
    float ka = by ? float(a3 + 1u) : float((w >> 18) & 31u), kb = by ? float(31u - a3) : float((w >> 23) & 31u);
    c6 = min(floor((c6 * ka + c * kb) * (by ? 0.03125 : 0.0625) + 0.5), 63.0);
  }
  vec4 u = unpackUnorm4x8(s).bgra;
  dst = (op == 0u || a3 == 0u) ? u : vec4((c6 * 4.0 + floor(c6 * 0.0625)) * (1.0 / 255.0), 1.0);
}
