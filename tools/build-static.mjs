import {mkdirSync,copyFileSync,readFileSync} from 'node:fs';
const manifest=JSON.parse(readFileSync('generator/manifest.json','utf8'));
const home=readFileSync('index.html','utf8'),player=readFileSync('concert.html','utf8');
const songs=JSON.parse(player.split('const T=')[1].split(';const grid')[0]);
if (songs.length!==manifest.totals.songs || manifest.branches.length!==songs.length) throw Error('Catalog mismatch');
mkdirSync('dist/artwork',{recursive:true});
for(const [i,s] of songs.entries()){
 const n=i+1, cover='artwork/'+String(n).padStart(2,'0')+'.jpg';
 if(s.n!==n||manifest.branches[i].n!==n||s.art!==cover||!home.includes("data-track='"+n+"'")) throw Error('Bad track '+n);
 if (readFileSync(cover).readUInt16BE()!==0xffd8)throw Error('Invalid JPEG '+cover);
 copyFileSync(cover,'dist/'+cover);
}
if (readFileSync('frost.webm').readUInt32BE()!==0x1a45dfa3)throw Error('Preview missing');
for(const file of ['index.html','concert.html','frost.webm'])copyFileSync(file,'dist/'+file);
console.log('Built '+songs.length+' tracks, public assets only');
