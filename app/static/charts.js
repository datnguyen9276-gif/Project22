'use strict';
// Biểu đồ SVG dùng dữ liệu thực của từng tập. Mọi khoảng cách dùng 6 biến gốc đã xử lý.
const colors=['#107972','#dc6627','#8155ab','#3579b0','#b13059','#779227','#d5a013','#35465a'];
const fmt=(v,d=0)=>Number(v).toLocaleString('vi-VN',{minimumFractionDigits:d, maximumFractionDigits:d});
const amount=n=>Number(n).toLocaleString('vi-VN',{maximumFractionDigits:2});
const pct=(v,d=1)=>fmt(100*v,d)+'%';
const sum=a=>a.reduce((x,y)=>x+y,0);
const dot=c=>`<i class="dot" style="background:${c}"></i>`;
const legend=(names,cs=colors)=>`<div class="legend">${names.map((x,i)=>`<span>${dot(cs[i])}${x}</span>`).join('')}</div>`;
const axes=(w,h,label,inner)=>`<svg role="img" aria-label="${label}" viewBox="0 0 ${w} ${h}" class="graph">${inner}</svg>`;
const range=(a,b,step)=>Array.from({length:Math.floor((b-a)/step)+1},(_,i)=>a+i*step);
function scatter(points,centers,variance,marker=null,key=2,example=null) {
    const mobile=window.innerWidth<620;
    const w=mobile?390:710,h=mobile?306:305,l=mobile?42:54,r=w-17,b=h-40,t=12;
    const xy=points.map(p=>[p[1],p[2]]).concat(centers,marker?[marker]:[]);
    const bounds=i=>{
        const a=xy.map(p=>p[i]), lo=Math.min(...a), hi=Math.max(...a);
        const step=Math.max(2,Math.ceil((hi-lo)/(mobile?5:8)));
        return [Math.floor(lo-.22),Math.ceil(hi+.22),step];
    };
    let [xmin,xmax,xs]=bounds(0),[ymin,ymax,ys]=bounds(1);
    // Khi minh họa khoảng cách trên mặt phẳng, hai trục phải cùng tỷ lệ.
    if(example){
        const keyPoints=[...centers,example.slice(1,3)];
        const limits=[0,1].map(i=>{
            const values=keyPoints.map(row=>row[i]);
            return [Math.min(...values),Math.max(...values)];
        });
        const spans=[r-l,b-t];
        const unit=Math.max(...limits.map(([lo,hi],i)=>(hi-lo+.94)/spans[i]));
        const equal=limits.map(([lo,hi],i)=>[(lo+hi-unit*spans[i])/2,(lo+hi+unit*spans[i])/2]);
        [[xmin,xmax],[ymin,ymax]]=equal;
        xs=ys=1;
        points=points.filter(([,a,b])=>a>xmin+.05&&a<xmax-.05&&b>ymin+.05&&b<ymax-.05);
    }
    const x=v=>l+(v-xmin)/(xmax-xmin)*(r-l),y=v=>b-(v-ymin)/(ymax-ymin)*(b-t);
    let lines=range(Math.ceil(xmin/xs)*xs,xmax,xs).map(v=>`<line class="gridline" x1="${x(v)}" x2="${x(v)}" y1="${t}" y2="${b}"/><text x="${x(v)}" y="${b+16}">${v}</text>`).join('');
    lines+=range(Math.ceil(ymin/ys)*ys,ymax,ys).map(v=>`<line class="gridline" x1="${l}" x2="${r}" y1="${y(v)}" y2="${y(v)}"/><text x="${l-13}" y="${y(v)+4}">${v}</text>`).join('');
    lines+=`<text x="${(r+l)/2}" y="${h-3}">PC1 (${pct(variance[0])})</text>
        <text transform="translate(12 ${(t+b)/2}) rotate(-90)">PC2 (${pct(variance[1])})</text>`;
    const dots=points.map(([id,a,b,g])=>{
        const distances=key===2 ? db.distances[id] : db.experiments[key].distances[id];
        const info=distances.map((d,i)=>'Tâm '+i+' · '+fmt(d,4)+(g===i?' ✓':'')).join('&#10;');
        return `<circle data-tip="Khách #${id} · Cụm ${g}&#10;Khoảng cách 6D&#10;${info}" cx="${x(a)}" cy="${y(b)}" r="${mobile?3:4.4}" fill="${colors[g]}" stroke="#fffdf7" stroke-width=".6" opacity="${example&&example[0]!==id ? .27 : .83}"/>`;
    }).join('');
    const marks=centers.map(([a,b],i)=>`<g data-tip="Tâm cụm ${i}" transform="translate(${x(a)} ${y(b)})"><path d="M0 -10 10 0 0 10 -10 0Z" fill="#15243d" stroke="white" stroke-width="2"/><circle r="3" fill="white"/></g>`).join('');
    const star=marker?`<g data-tip="Khách hàng vừa nhập" transform="translate(${x(marker[0])} ${y(marker[1])})"><circle r="15" fill="#ffad23" opacity=".28"/><path d="M0-12 3-4 12-4 5 2 8 11 0 6 -8 11 -5 2 -12-4 -3-4Z" stroke="#724507" fill="#ffc337" stroke-width="1.5"/></g>`:'';
    let highlight='';
    if(example){
        const [id,px,py]=example;
        highlight=centers.map(([a,b],i)=>`<line x1="${x(px)}" y1="${y(py)}" x2="${x(a)}" y2="${y(b)}" stroke="#173935" stroke-width="2.1" stroke-dasharray="4 3"/>`).join('');
        highlight+=`<circle cx="${x(px)}" cy="${y(py)}" r="10" fill="none" stroke="#10342f" stroke-width="2.5"/><rect x="${x(px)-24}" y="${y(py)-42}" width="48" height="23" rx="3" fill="#153e39"/><text x="${x(px)}" y="${y(py)-26}" style="fill:white">#${id}</text>`;
    }
    return axes(w,h,'Vị trí các khách hàng và tâm cụm trên hai trục PCA',lines+dots+highlight+marks+star);
}

function bars(labels,series,cs=colors,display=amount) {
    const maximum=Math.max(...series.flat(),1);
    return `<div class="bars">${labels.map((item,i)=>`<div class="barrow"><span>${item}</span><div>${series.map((values,j)=>`<div class="rail"><div style="width:${values[i]/maximum*100}%;background:${cs[j]}"></div><b title="${display(values[i])}">${display(values[i])}</b></div>`).join('')}</div></div>`).join('')}</div>`;
}
function stacked(values,names,cs){
    const total=sum(values);
    return `<div class="stack">${values.map((n,i)=>`<i style="width:${100*n/total}%;background:${cs[i]}"></i>`).join('')}</div>
      ${names.map((name,i)=>`<div class="line"><span>${dot(cs[i])}${name}</span><strong>${values[i]} <small>· ${pct(values[i]/total)}</small></strong></div>`).join('')}`;
}
function curve(series,names,precision=3,cs=colors){
    const w=480,h=240,lo=Math.min(...series.flat()),hi=Math.max(...series.flat()),dif=Math.max(.001,hi-lo);
    const mn=lo-.14*dif,mx=precision===3?Math.min(1,hi+.12*dif):hi+.12*dif;
    const x=i=>58+i*66,y=n=>196-174*(n-mn)/(mx-mn);
    let html=range(0,4,1).map(i=>{const v=mn+(mx-mn)*i/4;return `<line class="gridline" x1="55" x2="461" y1="${y(v)}" y2="${y(v)}"/><text x="26" y="${y(v)+4}">${fmt(v,Math.min(2,precision))}</text>`}).join('');
    html+=range(2,8,1).map(k=>`<text x="${x(k-2)}" y="220">K=${k}</text>`).join('');
    html+=`<path d="M58 16V197" stroke="#193f38" stroke-dasharray="3 3" opacity=".55"/><text x="92" y="12" style="fill:#16453f;font-weight:600">K chọn</text>`;
    series.forEach((values,j)=>{
        const path=values.map((n,i)=>[x(i),y(n)].join(',')).join(' ');
        if(series.length===1)html+=`<polygon points="58,196 ${path} 454,196" fill="${cs[j]}" opacity=".065"/>`;
        html+=`<polyline fill="none" points="${path}" stroke="${cs[j]}" stroke-width="2.7" stroke-linejoin="round"/>`+
            values.map((n,i)=>`<circle data-tip="K = ${i+2} · ${names[j]} · ${fmt(n,precision)}" cx="${x(i)}" cy="${y(n)}" r="${i===0?7.2:5}" fill="${cs[j]}" stroke="white" stroke-width="1.6"/>`).join('');
    });
    return axes(w,h,names.join(' và ')+' theo số cụm K',html)+legend(names,cs);
}
