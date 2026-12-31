# video.json

```json
{ "title": "...", "voice": "am_onyx", "speed": 1.08, "bpm": 92, "music": 0.8, "tail": 0.7,
  "lines": [ { "text": "spoken English", "pause": 0.12, "shots": [ { shot }, { shot } ] } ] }
```
Voices: `am_onyx` (deep, default for Kaze), `am_fenrir`, `am_michael`, `bm_george` (British). Keep one voice across the channel.

## Shot
The first shot starts with the line. Each later one needs `"on": "word"` (cuts as that word is said, must be in the text; the first match counts) or `"at": 0-1` (fraction of the line). Aim for 1.5-4 s per shot, never under 0.25.

| Key | Values |
|---|---|
| `set` | `dojo` courtyard, `forge`, `bamboo`, `study` (indoor, for showing objects), `castle` street with the keep, `field` battlefield |
| `time` | `day`, `dusk` (default), `night`, `fire`, `storm` (dark grey sky, pair with `fx: rain`) |
| `cam` | `wide`, `mid`, `close`, `low` (heroic), `top`, `orbit`, `object`, `pull`, `crash` (fast push-in), or `{"from":[x,y,z],"to":[..],"look":[..],"lookTo":[..]}` |
| `focus` | actor index (default 0) or `[x,y,z]`; required for a shot without actors |
| `fx` | `embers`, `petals`, `snow`, `rain`, `dust`, `sparks` |
| `trans` | `slash` (sword-cut wipe, the channel's signature: 2-4 per video), `flash` |
| `shake` | 0.05-0.2 for impacts |
| `labels` | `[{"text":"SHORT","y":0.24,"at":0.3,"size":62,"color":"#d0312d"}]`, or `"pos":[x,y,z]` to pin it to an object. Keep y between 0.12 and 0.55 |

Captions sit at 70 % of the height. Keep the subject above that.

## Actors
`{"cast":"kaze","pos":[x,z],"posTo":[x,z],"scale":1,"flip":false,"mood":"calm","pose":"idle","poseTo":"point","poseAt":0.25,"talk":true,"enter":"jump","swordLen":1,"wood":false}`

- `cast`: `kaze`, `smith`, `lord`, `rival`, `monk`, `villager`, `soldier`. The voice is Kaze's, so only he has `talk`.
- `mood`: `calm`, `fierce`, `shocked`, `smug`, `laugh`, `sad`, `doubt`
- `pose`: `idle`, `point`, `present`, `think`, `fist`, `shrug`, `cross`, `bow`, `scroll`, `hammer`; with a sword: `guard`, `raise`, `slash`, `inspect`
- `point` and `slash` reach far to the right: use `wide`, or `mid` with the actor at x -0.3 and `focus` `[0,1.5,0]`.
- `wood: true` draws the sword as a wooden bokken (brown, no steel shine).
- `y` lifts an actor (a rider on a horse prop, someone on a slope); `yTo` moves it there with `posTo`, so an actor can ride down a slope beside a prop that has a 3D `posTo`.
- `poseTo` changes the pose at `poseAt` (fraction of the shot): use it in most shots, on the stressed word.

People are about 2.2 units tall with their eyes near y 2.0 and hands at rest near y 1.1, x is right, z is toward the camera. A portrait frame is narrow: two people at x = -0.85 and 0.95 fill a `wide`. `mid`, `close` and `object` blur the background like a lens; `"dof": false` on a shot turns that off, for example when something behind the actor matters. An `object` shot shows about 1.7 units across.

Show Kaze in the hook, at the turn and at the end; in between let the action and the mechanism carry the picture. Avoid several talking-head shots in a row.

## Props
`{"type":"katana","pos":[x,y,z],"posTo":[..],"rot":[..],"scale":0.5,"spin":0.6,"pop":true}`
Built in: `lantern`, `plinth` (top at y 0.75), `katana` (2.9 long at scale 1, blade toward +x), `gold`, `post`, `rock`, `anvil`, `target`.

## custom.js: what the video explains
```js
export default {
  props: {
    clamshell: (o, S) => {                    // S: THREE, mat(color), glow(color), mesh, box, cyl, ball, rng
      const group = new S.THREE.Group();
      const edge = S.box(1, .2, .3, '#dfe7ec', 0, .5, 0, group);   // box(w,h,d,color,x,y,z,parent)
      return { group, update(t, k, d) { edge.rotation.z = Math.sin(t) * .1; } };  // t: s in the shot, k: 0-1, d: length
    } },
  sets: { ship: (g, S) => { S.box(8, .3, 20, '#7a4a2b', 0, 0, 0, g); } },
  cast: { queen: { skin:'#f3d3ae', kimono:'#1f6f63', trim:'#e8b93c', hakama:'#123f3a', sash:'#e8b93c', hair:'#1d1718', hat:null, hairstyle:'topknot', beard:null, age:0 } }
}
```
Helpers: `cyl(rTop,rBottom,h,color,x,y,z,parent,sides)`, `ball(r,color,x,y,z,parent)`. Surfaces get wear and wood grain by themselves; brown boxes become wood. For leaves, arrows, coins or crowds of small things use `S.many(parent,count,geometry,[colors],(i,r)=>[x,y,z,scale,rx,ry,rz])`. Use natural, slightly muted colours and rounded or bevelled shapes so new props match the realistic look. `cast` fields: `hat` kasa/jingasa/band/null, `hairstyle` ronin/wild/topknot/bald, `beard` stubble/mustache/long/null, `age` 0-3, `guard` wrist-wrap colour, `armor`, `swords`, `scar`, `scarf`.

Animate only from `t` or `k`, never from the clock or `Math.random()`: frames are drawn out of order by several workers. Build cutaways and oversized cross-sections: one clear moving part per shot, with a contrasting colour on the part being named.
