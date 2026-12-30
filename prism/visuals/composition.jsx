import React, {useEffect, useMemo, useState} from 'react';
import {Composition, registerRoot, useCurrentFrame, useVideoConfig, staticFile, delayRender, continueRender, cancelRender} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';

const col = (r,g,b) => new THREE.Color().setRGB(r/255,g/255,b/255,THREE.SRGBColorSpace);
const geom = new RoundedBoxGeometry(1,1,1,2,0.055);
const mat = new THREE.MeshStandardMaterial({roughness:0.68,metalness:0.015});
const groundMat = new THREE.MeshStandardMaterial({roughness:0.92});
function Scene({data, width, height}) {
  const [camera, boxes] = data;
  const lens = useMemo(() => new THREE.PerspectiveCamera(), []);
  lens.fov = THREE.MathUtils.radToDeg(2*Math.atan(960/camera[6]));
  lens.aspect = width/height;
  lens.near = 0.05;
  lens.far = 10000;
  lens.position.set(...camera.slice(0,3));
  lens.up.set(0,1,0);
  lens.lookAt(...camera.slice(3,6));
  lens.setViewOffset(1080,1920,36,230,1080,1920);
  lens.updateProjectionMatrix();
  const groundColor = col(...camera.slice(13,16));
  const bg = col(...camera.slice(10,13));
  // Render every authored transform, with real depth and physically lit geometry.
  const mesh = useMemo(() => new THREE.InstancedMesh(geom,mat,512),[]);
  const temp = useMemo(() => new THREE.Object3D(),[]);
  mesh.count = boxes.length;
  boxes.forEach((b,i)=>{
    temp.position.set(...b.slice(0,3));
    temp.scale.set(...b.slice(3,6));
    temp.rotation.set(...b.slice(6,9),'ZYX');
    temp.updateMatrix();
    mesh.setMatrixAt(i,temp.matrix);
    mesh.setColorAt(i,col(...b.slice(9,12)));
  });
  mesh.instanceMatrix.needsUpdate=true;
  if(mesh.instanceColor) mesh.instanceColor.needsUpdate=true;
  mesh.frustumCulled=false;
  mesh.castShadow=true; mesh.receiveShadow=true;
  return <ThreeCanvas width={width} height={height} camera={lens} gl={{antialias:true, toneMapping:THREE.NoToneMapping}} shadows>
    <color attach="background" args={[bg]}/>
    <hemisphereLight args={['#ffffff','#859aec',1.65]}/>
    <directionalLight position={[-7,12,9]} intensity={2.4} castShadow shadow-mapSize-width={1024} shadow-mapSize-height={1024} shadow-camera-left={-20} shadow-camera-right={20} shadow-camera-top={20} shadow-camera-bottom={-20} shadow-bias={-0.001}/>
    <directionalLight position={[8,5,-9]} intensity={0.65} color="#ffe9b3"/>
    <primitive object={mesh}/>
    <mesh rotation={[-Math.PI/2,0,0]} position={[0,-0.015,0]} receiveShadow>
      <planeGeometry args={[500,500]}/><meshStandardMaterial color={groundColor} roughness={0.94}/>
    </mesh>
  </ThreeCanvas>;
}
function Visual({sceneFile}) {
  const f=useCurrentFrame(); const {width,height}=useVideoConfig();
  const [data,setData]=useState(null);
  const [handle]=useState(()=>delayRender('Preparing original scene data'));
  useEffect(()=>{
    let mounted=true;
    fetch(staticFile(sceneFile)).then(r=>{if(!r.ok)throw Error('Missing scenes');return r.json()}).then(v=>{if(mounted){setData(v);continueRender(handle)}}).catch(cancelRender);
    return ()=>{mounted=false};
  },[sceneFile,handle]);
  return data?<Scene data={data[f]} width={width} height={height}/>:null;
}
registerRoot(()=> <Composition id="Diary3D" component={Visual} durationInFrames={30} fps={30} width={1080} height={1920} defaultProps={{sceneFile:'frames.json',frameCount:30}} calculateMetadata={({props})=>({durationInFrames:props.frameCount})}/>);
