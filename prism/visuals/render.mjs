import {bundle} from '@remotion/bundler';
import {renderFrames,selectComposition} from '@remotion/renderer';
import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const root=path.dirname(fileURLToPath(import.meta.url));
const [input,out]=process.argv.slice(2);
const count=JSON.parse(await fs.readFile(input,'utf8')).length;
const publicDir=path.dirname(path.resolve(input));
const inputProps={sceneFile:path.basename(input),frameCount:count};
const serveUrl=await bundle({entryPoint:path.join(root,'composition.jsx'),publicDir});
const browserExecutable=process.env.DIARY_CHROME||undefined;
const chromiumOptions={gl:'swangle'};
const composition=await selectComposition({serveUrl,id:'Diary3D',inputProps,browserExecutable,chromiumOptions});
const result=await renderFrames({serveUrl,composition,inputProps,browserExecutable,chromiumOptions,outputDir:null,imageFormat:'jpeg',jpegQuality:93,concurrency:2,
  onStart:()=>{},onFrameUpdate:(done)=>{if(done%150===0)console.log('Three + Remotion frames',done,'/',count)},
  onFrameBuffer:async (buf,index)=>fs.writeFile(path.join(out,String(index).padStart(6,'0')+'.jpg'),buf)});
await result.cleanup();
