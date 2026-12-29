import * as esbuild from 'esbuild';
await esbuild.build({entryPoints:['gltf-entry.js'],bundle:true,minify:true,format:'iife',outfile:'/home/claude/game/gltf-addon.js',
 plugins:[{name:'g',setup(b){b.onResolve({filter:/^three$/},()=>({path:'/home/claude/zombie/three-shim.js'}));}}]});
