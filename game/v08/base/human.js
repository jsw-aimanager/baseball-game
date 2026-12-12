import * as T from '../v05-release/vendor/three.module.js';
import {asset} from './asset.js';

const vec = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z);
const V = arr => new T.Vector3().fromArray(arr);
const X = vec(1, 0, 0), Y = vec(0, 1, 0), Z = vec(0, 0, 1);
const forward = vec(0, 0, -1);
const ease = (x, a, b) => T.MathUtils.smoothstep(x, a, b);
const envelope = (x, a, b, c, d) => ease(x, a, b) * (1 - ease(x, c, d));
const sides = ['Left', 'Right'];
const points = asset.joints.map(([, , p]) => V(p));
const jointIndex = new Map(asset.joints.map(([name], index) => [name, index]));
const dominant = index => asset.joints[asset.skinIndex[index * 4]][0];
const bare = /^RightHand/;
const insideGlove = /^LeftHand/;
const arm = /Arm$|Hand/;
const geometry = new T.BufferGeometry();
geometry.setAttribute('position', new T.Float32BufferAttribute(asset.positions, 3));
geometry.setAttribute('skinIndex', new T.Uint16BufferAttribute(asset.skinIndex, 4));
geometry.setAttribute('skinWeight', new T.Float32BufferAttribute(asset.skinWeight, 4));
geometry.setIndex(asset.faces);
geometry.computeVertexNormals();

const clipped = [], foreground = [], handFaces = [];
for (let i = 0; i < asset.faces.length; i += 3) {
    const tri = asset.faces.slice(i, i + 3);
    const names = tri.map(dominant);
    if (names.every(name => insideGlove.test(name))) continue;
    clipped.push(...tri);
    if (names.some(name => bare.test(name))) handFaces.push(tri);
    if (tri.every((v, k) => arm.test(names[k]) && Math.abs(asset.positions[3 * v]) > .28)) {
        foreground.push(...tri);
    }
}

// All skinned views read the same immutable bind-space attributes. Bone matrices
// and palette belong to the actor; only the index differs for first-person arms.
const makeIndex = faces => new T.BufferAttribute((asset.positions.length/3>65535
    ? new Uint32Array(faces) : new Uint16Array(faces)),1);
const bodyIndex = makeIndex(clipped), armsIndex = makeIndex(foreground);
const shoulderRest = Object.fromEntries(sides.map(side => {
    const i=jointIndex.get(side+'Shoulder');
    return [side,points[i].clone().sub(points[asset.joints[i][1]])];
}));
const fingerNames=['Index','Middle','Ring','Pinky','Thumb'];

function palette(jersey) {
    const colors = [], shirt = new T.Color(jersey), pants = new T.Color(0xccc8bb);
    const skin = new T.Color(0xac7054), trim = new T.Color(0x233446);
    const boot = new T.Color(0x202421), cap = shirt.clone().multiplyScalar(.78);
    for (let i = 0; i < asset.positions.length; i += 3) {
        const [x, y, z] = asset.positions.slice(i, i + 3);
        const bone=dominant(i/3);
        const sleeve = /Arm$/.test(bone) && y > 1.32;
        let color = skin;
        if (/Hand/.test(bone)) color = skin;
        else if (y < .119) color = boot;
        else if (y < .179) color = trim;
        else if (y < 1.05) color = pants;
        else if (y < 1.086 && !sleeve) color = trim;
        else if ((y < 1.52 && Math.abs(x) < .39) || (y < 1.57 && Math.abs(x) < .278)) color = shirt;
        else if (y > 1.78 && z > -.115) color = cap;
        colors.push(color.r, color.g, color.b);
    }
    return new T.Float32BufferAttribute(colors, 3);
}

function quatBasis(x, y, z) {
    return new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(x, y, z));
}



function q(b) { return b.getWorldQuaternion(new T.Quaternion()); }
function p(b) { return b.getWorldPosition(vec()); }
function worldRotation(bone, rotation) {
    bone.quaternion.copy(q(bone.parent).invert().multiply(rotation));
    bone.updateMatrixWorld(true);
}

function frame(direction, normal) {
    const z = normal.clone().addScaledVector(direction, -normal.dot(direction)).normalize();
    if (!z.lengthSq()) z.copy(X);
    return quatBasis(direction, z.clone().cross(direction).normalize(), z);
}

function pointJoint(bone, localAxis, localPlane, direction, plane) {
    const basis = frame(direction, plane);
    basis.multiply(frame(localAxis, localPlane).invert());
    worldRotation(bone, basis);
}

function twoBone(upper, middle, lower, target, hint, bendAxis, history = null, dt = 0) {
    const start = p(upper), offset = target.clone().sub(start);
    const scale = upper.getWorldScale(vec()).x;
    const a = middle.position.length() * scale, b = lower.position.length() * scale;
    const distance = T.MathUtils.clamp(offset.length(), Math.abs(a-b)+.003, a+b-.002);
    const direction = offset.lengthSq() > 1e-9 ? offset.normalize() : vec(0,-1,0);
    const bend = hint.clone().addScaledVector(direction, -hint.dot(direction));
    if (bend.lengthSq() < 1e-7) bend.copy(Z).addScaledVector(direction, -direction.z);
    if (bend.lengthSq() < 1e-7) bend.copy(X).addScaledVector(direction, -direction.x);
    bend.normalize();
    if (history?.direction) {
        // Transport the last elbow plane to the new wrist ray. When the preferred
        // elbow pole crosses the ray, turning to it in one sample would flip the arm.
        const transport = new T.Quaternion().setFromUnitVectors(history.direction,direction);
        const prior = history.bend.clone().applyQuaternion(transport);
        const change = Math.atan2(direction.dot(prior.clone().cross(bend)),prior.dot(bend));
        const limit = dt * 9;
        bend.copy(prior.applyAxisAngle(direction,T.MathUtils.clamp(change,-limit,limit)));
    }
    if (history) {
        history.direction=direction.clone();
        history.bend=bend.clone();
    }
    const along = (a*a - b*b + distance*distance) / (2*distance);
    const elbow = start.clone().addScaledVector(direction, along)
        .addScaledVector(bend, Math.sqrt(Math.max(0, a*a-along*along)));
    const plane = direction.clone().cross(bend).normalize();
    pointJoint(upper, middle.position.clone().normalize(), bendAxis, elbow.clone().sub(start).normalize(), plane);
    const end = start.addScaledVector(direction, distance);
    pointJoint(middle, lower.position.clone().normalize(), bendAxis, end.sub(elbow).normalize(), plane);
}

export function makeHuman(rig, jersey, firstPerson) {
    const root = new T.Group();
    root.name = 'MPFB2 visual skeleton';
    rig.root.add(root);
    const byName = {};
    const bones = asset.joints.map(([name, parent], i) => {
        const bone = new T.Bone();
        bone.name = name;
        bone.position.copy(points[i]);
        if (parent >= 0) bone.position.sub(points[parent]);
        byName[name] = bone;
        return bone;
    });
    asset.joints.forEach(([, parent], i) => (parent < 0 ? root : bones[parent]).add(bones[i]));
    const material = new T.MeshStandardMaterial({vertexColors: true, roughness: .84});
    const color = palette(jersey);
    function skinned(index) {
        const g = new T.BufferGeometry();
        for (const [name, attr] of Object.entries(geometry.attributes)) g.setAttribute(name, attr);
        g.setIndex(index);
        g.setAttribute('color', color);
        const mesh = new T.SkinnedMesh(g, material);
        mesh.castShadow = mesh.receiveShadow = true;
        mesh.frustumCulled = false; // A reaching arm can exceed the bind-pose bounds.
        root.add(mesh);
        return mesh;
    }
    const body = skinned(bodyIndex);
    if (firstPerson) body.layers.set(1);
    const arms = firstPerson ? skinned(armsIndex) : null;
    if (arms) arms.castShadow = false;
    // Bind in the actor's model space. At setup the gameplay actor is already scaled.
    root.updateWorldMatrix(true, true);
    const skel = new T.Skeleton(bones);
    body.bind(skel);
    if (arms) arms.bind(skel);

    // Preserve the real game pocket. Only the unattached glove's appearance follows
    // the new wrist during a delivery. It returns to the authoritative pocket before catching.
    const visualGlove = rig.glove.clone(true);
    const visualPocket = visualGlove.children[rig.glove.children.indexOf(rig.pocket)];
    const gloveMorphs = [];
    const original = [], duplicates = [];
    rig.glove.traverse(o => { if (o.isMesh) original.push(o); });
    visualGlove.traverse(o => { if (o.isMesh) duplicates.push(o); });
    original.forEach((mesh,i) => {
        mesh.visible=false;
        duplicates[i].visible=true;
        if (mesh.morphTargetInfluences) gloveMorphs.push([mesh,duplicates[i]]);
    });
    root.add(visualGlove);
    const wristHistory = {}, elbowHistory = {Left:{},Right:{}};
    const bindHips = byName.Hips.position.clone();
    const bindHands = {};
    for (const side of sides) {
        const wrist = byName[side+'Hand'];
        const direction = byName[side+'HandMiddle1'].position.clone().normalize();
        const towardsThumb = byName[side+'HandThumb1'].position.clone();
        const palm = direction.clone().cross(towardsThumb).normalize().multiplyScalar(side==='Right'?1:-1);
        const mount = frame(Y.clone().negate(),Z.clone().negate()).multiply(frame(direction,palm).invert());
        const socket = direction.clone().multiplyScalar(.097).addScaledVector(palm,.109);
        bindHands[side]={direction,palm,mount,socket};
    }
    const fingerPose=sides.flatMap(side=>fingerNames.flatMap((finger,index)=>
        [1,2,3].map(j=>{
            const bone=byName[side+'Hand'+finger+j], {palm,direction}=bindHands[side];
            const axis=bone.children[0]?.position.clone().cross(palm).normalize()
                ?? direction.clone().cross(palm).normalize();
            const thumb=finger==='Thumb', rest=thumb ? .08 : .13+index*.046;
            const amount=(thumb?[.15,.14,.12]:[.29,.42,.28])[j-1];
            return {bone,axis,rest,amount};
        })
    ));
    const handVertices = [], soleVertices = {Left: [], Right: []};
    const palmIndex = jointIndex.get('RightHand');
    let palmVertex = -1, palmDistance = Infinity;
    const soleBind = {}, heelIndex = {};
    for (const side of sides) {
        const idx = jointIndex.get(side+'Foot');
        soleBind[side] = points[idx].y - .006;
    }
    for (let i = 0; i < asset.positions.length/3; i++) {
        const name = dominant(i);
        const v = vec().fromArray(asset.positions, i*3);
        if (bare.test(name)) handVertices.push(i);
        if (asset.skinIndex[i*4] === palmIndex) {
            const d = v.distanceTo(points[palmIndex].clone().addScaledVector(bindHands.Right.direction,.073).addScaledVector(bindHands.Right.palm,.017));
            if (d < palmDistance) { palmDistance = d; palmVertex = i; }
        }
        if (v.y < .017 && Math.abs(v.x) > .03) soleVertices[v.x > 0 ? 'Left' : 'Right'].push(i);
    }
    for (const side of sides) {
        heelIndex[side] = soleVertices[side].reduce((a,i)=>asset.positions[i*3+2]>asset.positions[a*3+2]?i:a);
    }
    const sampleVertex = i => {
        const at = vec().fromBufferAttribute(body.geometry.attributes.position, i);
        return body.localToWorld(body.applyBoneTransform(i, at));
    };
    const anchor = {}, feet = {}, shoePitch = {}, footYaw = {}, footStage = {};
    let previous, previousPhase = 0, delivery, swing = null, lastSwing = 1, crawl = 0, mix = 0;
    let handMotion, previousWristLocal, gaitSpeed=0;

    let gaitDirection = vec(), load = 0, curl = 0;
    const restFoot = side => vec(side === 'Left' ? .125 : -.125, 0, -.025);

    function pose({dt, phase = 0, power = .5, low = 0, fielding = 0, jump = 0,
                   short = false, hasBall = false, activeHand = false, released = false, gripGoal = null, reset = false,
                   receiving = true, headPitch = 0}) {
        const yaw = q(rig.root);
        const actor = p(rig.root);
        const at = v => rig.root.localToWorld(v);
        const move = previous ? actor.clone().sub(previous).setY(0) : vec();
        previous = actor;
        const teleport = reset || move.length() > .48;
        if (teleport) {
            swing=null; delivery=null; lastSwing=1; previousPhase=0; crawl=0;
            wristHistory.Right=null; handMotion=null; previousWristLocal=null; gaitSpeed=0;
            for (const side of sides) {
                elbowHistory[side]={};
                delete anchor[side]; delete feet[side]; delete footYaw[side];
            }
            move.set(0,0,0);
        }
        const instantaneous = move.length()/Math.max(dt,.002);
        // Key release can replace the movement segment in one physics tick.
        // Predict a real step from sustained velocity, not that root correction.
        gaitSpeed+=(Math.min(instantaneous,5)-gaitSpeed)*(1-Math.exp(-dt*19));
        const speed=Math.min(gaitSpeed,instantaneous+.15);
        const running = gaitSpeed > 3.05;
        const weight = T.MathUtils.clamp(speed/.85,0,1)*(1-low);
        crawl += (weight-crawl)*Math.min(1,dt*10);
        const playerYaw = Math.atan2(-forward.clone().applyQuaternion(yaw).x,-forward.clone().applyQuaternion(yaw).z);
        for (const side of sides) {
            anchor[side] ??= at(restFoot(side));
            footYaw[side] ??= playerYaw;
        }
        if (speed>.055 && phase===0) {
            const direction=move.clone().normalize();
            if (gaitDirection.dot(direction)<.15) gaitDirection.copy(direction);
            else gaitDirection.lerp(direction,Math.min(1,dt*16)).normalize();
        }
        if (phase>0 && previousPhase===0) {
            swing=null;
            delivery={};
            for (const side of sides) {
                const from=feet[side]?.clone() ?? anchor[side].clone();
                from.y=0;
                const stride=short?0:.19+.19*power;
                const to=side==='Left'&&!short?at(restFoot(side).addScaledVector(forward,stride)):from.clone();
                delivery[side]={from,to};
            }
        }
        if (phase===0 && previousPhase>0) {
            for (const side of sides) anchor[side].copy(feet[side]).setY(0);
        }
        previousPhase=phase;
        if (phase===0 && !swing && jump<.025) {
            const moving=speed>.15 && gaitDirection.lengthSq()>.5;
            const stride=running?.48:.29;
            const behind = sides.map(side=>at(restFoot(side)).sub(anchor[side]).dot(gaitDirection));
            let index=1-lastSwing;
            // At a turn the trailing foot can be a whole step behind even if it
            // last swung. Prefer releasing that foot before the leg overextends.
            if (Math.abs(behind[0]-behind[1])>.30) index=behind[0]>behind[1]?0:1;
            if (!moving) {
                index=anchor.Left.distanceTo(at(restFoot('Left')))>anchor.Right.distanceTo(at(restFoot('Right')))?0:1;
            }
            const side=sides[index], neutral=at(restFoot(side));
            const spacing=neutral.distanceTo(anchor[side]);
            if ((moving && (spacing>.055 || anchor[sides[1-index]].distanceTo(at(restFoot(sides[1-index])))>.035)) ||
                (!moving && spacing>.066)) {
                const time=moving?T.MathUtils.clamp(stride/Math.max(speed,1.15),.112,.23):.19;
                const end=neutral.clone();
                if (moving) end.addScaledVector(gaitDirection,Math.min(stride,speed*time)*.90);
                swing={side,index,from:anchor[side].clone(),to:end,time,age:0,yaw:playerYaw,fromYaw:footYaw[side],moving};
            }
        }
        if (swing) swing.age+=dt;
        mix=swing?T.MathUtils.clamp(swing.age/swing.time,0,1):0;
        for (const side of sides) {
            shoePitch[side]=0;
            footStage[side]='support';
            feet[side]=anchor[side].clone();
            if (phase>0 && delivery) {
                const plan=delivery[side], u=ease(phase,.025,.32);
                feet[side].copy(plan.from).lerp(plan.to,side==='Left'?u:0);
                if (side==='Left'&&!short&&phase<.32) {
                    feet[side].y+=Math.sin(Math.PI*u)*.09;
                    footStage[side]='swing';
                }
                if (phase>.74&&side==='Right'&&!short) {
                    const recovery=ease(phase,.74,1);
                    feet[side].lerp(at(restFoot(side)),recovery);
                    feet[side].y+=.055*Math.sin(Math.PI*recovery);
                    footStage[side]='swing';
                }
            } else if (swing?.side===side) {
                const u=ease(mix,0,1);
                feet[side].copy(swing.from).lerp(swing.to,u);
                feet[side].y+=Math.sin(Math.PI*mix)*(swing.moving?(running?.116:.065):.045);
                shoePitch[side]=.15*Math.sin(2*Math.PI*mix);
                footStage[side]='swing';
                if (mix>=1) {
                    anchor[side].copy(swing.to);
                    footYaw[side]=swing.yaw;
                    footStage[side]='support';
                }
            }
            if (jump>.02) footStage[side]='air';
            feet[side].y+=jump;
        }
        const stance=1-(swing?.index??lastSwing);
        if (swing&&mix>=1) {lastSwing=swing.index;swing=null;}

        const coil = envelope(phase,.015,.22,.28,.52);
        const hipDrive = envelope(phase,.26,.43,.57,.95);
        const chestDrive = envelope(phase,.34,.56,.66,.99);
        const shift = short ? .025 : .08+.13*power;
        const lateral = (stance === 0 ? .033 : -.033)*crawl*Math.sin(Math.PI*mix);
        const follow = envelope(phase,.52,.75,.83,.999);
        const drop = Math.max(low*.43,fielding*.33);
        load += (drop-load)*Math.min(1,dt*17);
        const pelvis = byName.Hips;
        pelvis.position.copy(bindHips).add(vec(lateral + shift*.24*coil,
            -.025 - load + jump + crawl*.018*Math.sin(mix*Math.PI) - hipDrive*.033,
            .07*coil - shift*hipDrive - shift*.35*follow + load*.33));
        pelvis.rotation.set(-.15*load-.06*follow, (.20+.16*power)*coil-(.27+.21*power)*hipDrive, -.05*coil+.04*follow);
        byName.Spine.rotation.set(-.33*load+.06*coil-.12*follow, -.06*hipDrive, -.25*lateral);
        byName.Spine1.rotation.set(-.28*load-.15*follow,.12*coil-.21*chestDrive,.045*follow);
        byName.Spine2.rotation.set(-.48*load-.20*follow,.22*coil-.39*chestDrive,.09*follow);
        byName.Neck.rotation.set(.20*load+headPitch*.22,.12*chestDrive,0);
        byName.Head.rotation.set(.24*load+headPitch*.35,-.13*coil+.18*chestDrive,0);
        for (const side of sides) byName[side+'Shoulder'].position.copy(shoulderRest[side]);
        byName.LeftShoulder.rotation.set(.04*coil,-.13*chestDrive,.12*chestDrive);
        byName.RightShoulder.rotation.set(-.09*coil,.12*coil-.11*chestDrive,-.17*coil-.12*chestDrive);
        root.updateMatrixWorld(true);
        // Put the pelvis within reach of the support foot before asking the knee to bend.
        let dropToContact=0;
        for (const side of sides) {
            if (footStage[side]!=='support') continue;
            const hip=p(byName[side+'UpLeg']);
            const delta=hip.sub(feet[side]).addScaledVector(Y,-soleBind[side]*rig.root.scale.y);
            const length=(byName[side+'Leg'].position.length()+byName[side+'Foot'].position.length())*rig.root.scale.y-.005;
            const ceiling=Math.sqrt(Math.max(.025,length*length-delta.x*delta.x-delta.z*delta.z));
            dropToContact=Math.max(dropToContact,delta.y-ceiling);
        }
        if(dropToContact>.001) {
            pelvis.position.y-=Math.min(.31,dropToContact/rig.root.scale.y);
            root.updateMatrixWorld(true);
        }
        for (const side of sides) {
            const ankle = feet[side].clone().addScaledVector(Y, soleBind[side]*rig.root.scale.y);
            const plantedYaw=footYaw[side];
            const turn=swing?.side===side
                ? Math.atan2(Math.sin(swing.yaw-swing.fromYaw),Math.cos(swing.yaw-swing.fromYaw))*ease(mix,0,1)
                : 0;
            const footQ = new T.Quaternion().setFromAxisAngle(Y,plantedYaw+turn)
                .multiply(new T.Quaternion().setFromAxisAngle(X,shoePitch[side]));
            twoBone(byName[side+'UpLeg'],byName[side+'Leg'],byName[side+'Foot'], ankle,
                vec(side==='Left'?.10:-.10,0,-1).applyQuaternion(yaw),X);
            worldRotation(byName[side+'Foot'],footQ);
            byName[side+'ToeBase'].rotation.x=-shoePitch[side]*.55;
        }

        for (const side of sides) {
            const right = side === 'Right';
            const hand = byName[side+'Hand'], upper = byName[side+'Arm'], fore = byName[side+'ForeArm'];
            const legacy = rig.bones[right ? 'Rhand' : 'Lhand'];
            const {mount,socket} = bindHands[side];
            const handQ = q(legacy).multiply(mount);
            let handGoal = p(legacy);
            const coupled=right&&(hasBall||(!released&&phase>0)||activeHand&&!released);
            if (coupled) {
                if (wristHistory.Right) handQ.copy(wristHistory.Right.clone().rotateTowards(handQ,dt*17));
                handGoal = (gripGoal??p(rig.grip)).clone()
                    .addScaledVector(socket.clone().applyQuaternion(handQ),-rig.root.scale.x);
            } else if (right) {
                const armSwing=crawl*(stance===0?-1:1)*Math.cos(mix*Math.PI);
                const rest=at(vec(-.24,.98-load*.74,-.105+.16*armSwing));
                // After release the old grip has no ball. Continue from the actual
                // rendered wrist and follow its momentum before settling at rest.
                const finish=phase>0?at(vec(.12,1.08,-.32)):rest;
                handQ.copy(yaw).multiply(mount).multiply(new T.Quaternion().setFromAxisAngle(Z,.25+armSwing*.25));
                if (wristHistory.Right) handQ.copy(wristHistory.Right.clone().rotateTowards(handQ,dt*13));
                handGoal=finish;
                if (handMotion) {
                    const desired=finish.clone().sub(handMotion.position).multiplyScalar(13);
                    if (desired.length()>4.6) desired.setLength(4.6);
                    const velocity=handMotion.velocity.clone().lerp(desired,1-Math.exp(-dt*16));
                    handGoal=handMotion.position.clone().addScaledVector(velocity,dt);
                }
            }
            const pole = right
                ? vec(-.67-.34*coil,-.85+.90*coil,-.08+.18*chestDrive)
                : vec(.63,-.9,.12);
            const shoulder = byName[side+'Shoulder'];
            const reach = handGoal.clone().sub(p(upper));
            const excess = reach.length()-(fore.position.length()+hand.position.length())*rig.root.scale.x;
            if (excess>0) {
                const local=reach.normalize().applyQuaternion(q(shoulder.parent).invert());
                shoulder.position.addScaledVector(local,Math.min(.085,excess)/rig.root.scale.x);
                shoulder.updateMatrixWorld(true);
            }
            const bendAxis=fore.position.clone().cross(hand.position).normalize();
            twoBone(upper,fore,hand,handGoal,pole.applyQuaternion(yaw),bendAxis,elbowHistory[side],dt);

            if (coupled&&previousWristLocal) {
                // Put the axial part of wrist twist into forearm pronation. A
                // rotation around the elbow-to-wrist axis does not move the grip.
                const desiredLocal=q(fore).invert().multiply(handQ);
                const delta=desiredLocal.multiply(previousWristLocal.clone().invert());
                const foreAxis=hand.position.clone().normalize();
                const twist=2*Math.atan2(delta.x*foreAxis.x+delta.y*foreAxis.y+delta.z*foreAxis.z,delta.w);
                const shortest=Math.atan2(Math.sin(twist),Math.cos(twist));
                fore.quaternion.multiply(new T.Quaternion().setFromAxisAngle(foreAxis,
                    T.MathUtils.clamp(shortest*.65,-.35,.35)));
                fore.updateMatrixWorld(true);
            }
            worldRotation(hand,handQ);
            if (right) {
                if (!coupled&&previousWristLocal) {
                    hand.quaternion.copy(previousWristLocal.clone().rotateTowards(hand.quaternion,dt*28));
                    hand.updateMatrixWorld(true);
                }
                previousWristLocal=hand.quaternion.clone();
                const position=p(hand);
                const velocity=handMotion?position.clone().sub(handMotion.position).divideScalar(Math.max(dt,.002)):vec();
                if (velocity.length()>8) velocity.setLength(8);
                handMotion={position,velocity};
            }
            wristHistory[side]=q(hand);
        }
        const needed = hasBall || (!released && phase > 0) ? 1 : activeHand&&!released ? .45 : 0;
        curl += (needed-curl)*Math.min(1,dt*19);
        for (const {bone,axis,rest,amount} of fingerPose)
            bone.quaternion.setFromAxisAngle(axis,rest+amount*curl);
        const displacement = p(byName.LeftHand).sub(p(rig.bones.Lhand));
        const spare = envelope(phase,.08,.31,.72,.98);
        visualGlove.position.copy(root.worldToLocal(p(rig.glove).addScaledVector(displacement,spare)));
        visualGlove.quaternion.copy(q(root).invert().multiply(q(rig.glove)));
        visualGlove.scale.copy(rig.glove.scale);
        visualPocket.position.copy(rig.pocket.position);
        for (const [from,to] of gloveMorphs) {
            to.morphTargetInfluences.splice(0,to.morphTargetInfluences.length,...from.morphTargetInfluences);
        }
        root.updateMatrixWorld(true);
    }

    function metrics() {
        const vertices = handVertices.map(sampleVertex), grip=p(rig.grip);
        const distances = vertices.map(v=>v.distanceTo(grip));
        const palms = sampleVertex(palmVertex);
        return {
            pelvis:p(byName.Hips).toArray(), chest:p(byName.Spine2).toArray(),
            hipQ:q(byName.Hips).toArray(), chestQ:q(byName.Spine2).toArray(),
            armQ:q(byName.RightArm).toArray(), forearmQ:q(byName.RightForeArm).toArray(),
            wristLocal:byName.RightHand.quaternion.toArray(),
            wristWorld:q(byName.RightHand).toArray(),
            renderedWrist:p(byName.RightHand).toArray(),
            grip:grip.toArray(), pocket:p(rig.pocket).toArray(), palm:palms.toArray(),
            handSurfaceM:Math.min(...distances),
            gloveVisualPocketM:p(visualPocket).distanceTo(p(rig.pocket)),
            gloveCuffToWristM:p(byName.LeftHand).distanceTo(p(rig.bones.Lhand)),
            insideBallVertices:distances.filter(distance=>distance<.0335).length,
            feet:Object.fromEntries(sides.map(side=>[side,{
                anchor:feet[side]?.toArray(),
                stage:footStage[side],
                planted:anchor[side]?.toArray(),
                ankle:p(byName[side+'Foot']).toArray(),
                lowest:Math.min(...soleVertices[side].map(i=>sampleVertex(i).y)),
                heel:sampleVertex(heelIndex[side]).toArray(),
            }])),
        };
    }
    function handContact(center, radius) {
        // Measure the closest point of the actual skinned triangles, in world
        // metres. This also catches crossings between mesh vertices.
        const surface = new Map(), target=vec(), triangle=new T.Triangle();
        let minimum=Infinity, penetrating=0;
        for (const ids of handFaces) {
            const vertices=ids.map(i=>{
                if(!surface.has(i))surface.set(i,sampleVertex(i));
                return surface.get(i);
            });
            triangle.set(...vertices).closestPointToPoint(center,target);
            const distance=center.distanceTo(target);
            minimum=Math.min(minimum,distance);
            if (distance<radius-.001) penetrating++;
        }
        return {minimum, depth:Math.max(0,radius-minimum), penetrating};
    }
    return {pose, root, body, arms, metrics, handContact};
}
