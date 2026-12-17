// Pasca-proses: blur gerak kamera (per piksel, dari matriks kamera frame sebelumnya), tilt-shift, grading sinematik.
import * as THREE from 'three';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';

const VS = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }';

export function motionBlurPass() {
  return new ShaderPass({
    uniforms: { tDiffuse: { value: null }, uInvVP: { value: new THREE.Matrix4() }, uPrevVP: { value: new THREE.Matrix4() },
                uPlaneY: { value: 0.5 }, uK: { value: 0.32 }, uMax: { value: 0.035 } },
    vertexShader: VS,
    fragmentShader: `uniform sampler2D tDiffuse; uniform mat4 uInvVP, uPrevVP; uniform float uPlaneY, uK, uMax; varying vec2 vUv;
      void main(){
        vec2 ndc = vUv*2.0-1.0;
        vec4 a = uInvVP*vec4(ndc,-1.0,1.0); a/=a.w; vec4 b = uInvVP*vec4(ndc,1.0,1.0); b/=b.w;
        vec3 d = b.xyz-a.xyz; vec3 P = b.xyz;
        if (d.y < -1e-6) { float tt = (uPlaneY-a.y)/d.y; if (tt > 0.0 && tt < 1.0) P = a.xyz + d*tt; }
        vec4 q = uPrevVP*vec4(P,1.0); vec2 v = vec2(0.0);
        if (q.w > 0.0) v = (ndc - q.xy/q.w)*0.5*uK;
        float L = length(v); if (L > uMax) v *= uMax/L;
        vec4 c = vec4(0.0);
        for (int i=0;i<12;i++){ float k = float(i)/11.0 - 0.5; c += texture2D(tDiffuse, vUv - v*k); }
        gl_FragColor = c/12.0; }`,
  });
}

export function tiltShiftPass(dir) {
  return new ShaderPass({
    uniforms: { tDiffuse: { value: null }, uDir: { value: new THREE.Vector2(...dir) }, uAmt: { value: 0 }, uRes: { value: new THREE.Vector2(1080, 1920) },
                uTop: { value: 0.62 }, uBot: { value: 0.18 } },
    vertexShader: VS,
    fragmentShader: `uniform sampler2D tDiffuse; uniform vec2 uDir, uRes; uniform float uAmt, uTop, uBot; varying vec2 vUv;
      void main(){
        float k = smoothstep(uTop, 1.0, vUv.y)*1.0 + smoothstep(uBot, 0.0, vUv.y)*0.55;
        float r = uAmt*k; if (r < 0.05) { gl_FragColor = texture2D(tDiffuse, vUv); return; }
        vec2 o = uDir/uRes*r; vec4 c = vec4(0.0); float w = 0.0;
        for (int i=-4;i<=4;i++){ float g = exp(-float(i*i)/8.0); c += texture2D(tDiffuse, vUv + o*float(i))*g; w += g; }
        gl_FragColor = c/w; }`,
  });
}

export function gradePass() {
  return new ShaderPass({
    uniforms: { tDiffuse: { value: null }, uT: { value: 0 }, uFade: { value: 1 }, uVig: { value: 0.42 }, uCA: { value: 0.35 }, uGrain: { value: 0.03 }, uBlack: { value: 0 },
                uSat: { value: 1.12 }, uCon: { value: 0.12 }, uWarm: { value: 0.0 }, uFlash: { value: 0 } },
    vertexShader: VS,
    fragmentShader: `uniform sampler2D tDiffuse; uniform float uT, uFade, uVig, uCA, uGrain, uSat, uCon, uWarm, uFlash, uBlack; varying vec2 vUv;
      float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233)))*43758.5453); }
      void main(){
        vec2 d = vUv-0.5; float r2 = dot(d,d);
        vec2 off = d*r2*0.012*uCA;
        vec3 c = vec3(texture2D(tDiffuse, vUv+off).r, texture2D(tDiffuse, vUv).g, texture2D(tDiffuse, vUv-off).b);
        float l = dot(c, vec3(0.299,0.587,0.114));
        c = mix(vec3(l), c, uSat);
        c = c + (c-0.5)*uCon*(1.0-abs(c-0.5)*2.0);
        c = max(c - uBlack, 0.0) / (1.0 - uBlack);   // titik hitam: malam benar-benar gelap, tidak berembun
        vec3 sh = vec3(-0.02, 0.012, 0.035), hi = vec3(0.035, 0.012, -0.03);
        c += mix(sh, hi, smoothstep(0.2, 0.8, l)) * (0.8 + uWarm);
        c += vec3(0.05, 0.02, -0.03)*uWarm;
        c *= 1.0 - uVig*smoothstep(0.12, 0.62, r2*1.6);
        c += (h(vUv*vec2(1080.0,1920.0) + fract(uT*7.13)*91.7) - 0.5)*uGrain;
        c = mix(c, vec3(1.0), uFlash);
        gl_FragColor = vec4(clamp(c*uFade, 0.0, 1.0), 1.0); }`,
  });
}
