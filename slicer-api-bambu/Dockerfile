ARG BAMBUDDY_RELEASE="bambuddy-1.4.0"

FROM ghcr.io/maziggy/bambu-studio-api:${BAMBUDDY_RELEASE}

LABEL \
  org.opencontainers.image.title="Bambuddy Slicer API (Bambu Studio)" \
  org.opencontainers.image.description="A headless Bambu Studio sidecar container for cloud-independent slicing in Bambuddy." \
  org.opencontainers.image.source="https://github.com/connormxy/homeassistant-addon-bambuddy" \
  org.opencontainers.image.licenses="AGPL-3.0-or-later"

ENV PORT=3001 \
    DATA_PATH="" \
    SLICER_FLAVOR=bambu

EXPOSE 3001

HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
    CMD curl -fsS http://127.0.0.1:3001/health || exit 1

CMD ["node", "-e", "const fs=require('fs'),http=require('http'),cp=require('child_process');(async()=>{let dp=process.env.DATA_PATH||'';if(!dp){let id='';if(process.env.SUPERVISOR_TOKEN){const raw=await new Promise((res,rej)=>{const req=http.get('http://supervisor/addons/self/info',{headers:{Authorization:'Bearer '+process.env.SUPERVISOR_TOKEN},timeout:5000},r=>{let b='';r.on('data',c=>b+=c);r.on('end',()=>r.statusCode===200?res(b):rej(new Error('HTTP '+r.statusCode)));});req.on('error',rej);req.on('timeout',()=>{req.destroy();rej(new Error('timeout'));});});const parsed=JSON.parse(raw);id=(parsed&&parsed.data&&parsed.data.slug)||'';if(!id)throw new Error('Empty slug from /addons/self/info');}else{id=process.env.HOSTNAME||'';}const low=id.toLowerCase();dp=low.includes('local')?'/share/bambuddy-local/slicer/bambu':low.includes('dev')?'/share/bambuddy-dev/slicer/bambu':'/share/bambuddy/slicer/bambu';}fs.mkdirSync(dp,{recursive:true});console.log('Using DATA_PATH='+dp);let stopping=false;const child=cp.spawn(process.execPath,['/app/dist/index.js'],{stdio:'inherit',env:{...process.env,DATA_PATH:dp}});for(const sig of ['SIGTERM','SIGINT']){process.on(sig,()=>{stopping=true;child.kill(sig);});}child.on('exit',(code,sig)=>{if(stopping&&sig)process.exit(0);if(sig){process.removeAllListeners(sig);process.kill(process.pid,sig);}process.exit(code??1);});})().catch(e=>{console.error('FATAL resolving DATA_PATH:',e.message);process.exit(1);});"]
