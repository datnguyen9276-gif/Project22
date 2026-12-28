'use strict';
const $=q=>document.querySelector(q);
const $$=q=>Array.from(document.querySelectorAll(q));
const main=$('#main'), modal=$('#modal'),tip=$('#tip');
const paths={
 home:'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',
 person:'M15 21v-2a5 5 0 0 0-5-5H8a5 5 0 0 0-5 5v2 M13 7a4 4 0 1 1-8 0 4 4 0 0 1 8 0 M19 9v6m-3-3h6',
 users:'M15 21v-2a5 5 0 0 0-5-5H8a5 5 0 0 0-5 5v2 M13 7a4 4 0 1 1-8 0 4 4 0 0 1 8 0 M16 3a4 4 0 0 1 0 8m1 3a5 5 0 0 1 4 5v2',
 chart:'M3 3v17a1 1 0 0 0 1 1h17 M7 15l4-5 4 3 6-8 M16 5h5v5',
 layers:'m12 3 10 5-10 5L2 8z M2 12l10 5 10-5 M2 16l10 5 10-5',
 ring:'M10 3a9 9 0 1 0 11 11H10z M14 2v8h8a9 9 0 0 0-8-8z',
 box:'m12 2 9 5v10l-9 5-9-5V7z M3 7l9 5 9-5 M12 12v10 M7.5 4.5l9 5',
 help:'M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0 M9 9a3 3 0 1 1 5 2.3c-1 .8-2 .9-2 2.7m0 3h.01',
 arrow:'M4 12h16m-6-6 6 6-6 6', next:'m9 5 7 7-7 7',
 close:'M6 6l12 12M6 18 18 6',down:'m6 9 6 6 6-6',
 plus:'M12 5v14M5 12h14', reset:'M3 11a9 9 0 1 1 2 7M3 4v7h7',
 info:'M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0 M12 11v6m0-10v.4',
 graph:'M4 3v17h17 M9 8v8m5-12v12m5-6v6',
 expand:'M9 4H4v5m11-5h5v5M9 20H4v-5m11 5h5v-5',
 book:'M3 5a9 9 0 0 1 9 1 9 9 0 0 1 9-1v14a9 9 0 0 0-9 1 9 9 0 0 0-9-1z M12 6v14',
 check:'m5 12 4 4L19 6',alert:'M12 9v4m0 4h.01 M10.3 4 2 19a1.5 1.5 0 0 0 1.5 2h17a1.5 1.5 0 0 0 1.5-2L13.7 4a2 2 0 0 0-3.4 0Z',
 scope:'M20 12a8 8 0 1 1-16 0 8 8 0 0 1 16 0M12 2v5m0 10v5M2 12h5m10 0h5M12 12h.01',
 basket:'M2 9h20l-3 11H5z M6 9l4-6m8 6-4-6m-5 10v3m6-3v3',
 leaf:'M4 20 15 9M5 18C-2 5 15 6 20 3c1 13-3 20-15 15',
 download:'M12 3v12m-5-5 5 5 5-5M4 15v5h16v-5',
 dots:'M5 4v.5M8 13v.5M13 6v.5M4 18v.5M14 16v.5M19 9v.5',
 spark:'M12 3l2.4 6.6L21 12l-6.6 2.4L12 21l-2.4-6.6L3 12l6.6-2.4Z'
};
const icon=(id,size=18)=>`<svg aria-hidden="true" width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"><path d="${paths[id]}"/></svg>`;
const menu=[['tong-quan','Tổng quan','home'],['phan-tich','Phân tích khách','person'],['phan-khuc','So sánh cụm','layers'],['danh-gia','Đánh giá mô hình','chart'],['doi-chung','Đối chứng','graph']];
const groups=['Đồ tươi','Sữa','Tạp hóa','Đông lạnh','Tẩy rửa và giấy','Đặc sản'];
const sets={all:'Tất cả khách hàng',train:'Huấn luyện',validation:'Xác thực',test:'Kiểm thử'};
const sampleNames={tap_hoa:'Tạp hóa và sữa',do_tuoi:'Đồ tươi và đông lạnh',gan_ranh_gioi:'Gần ranh giới',xa_tam:'Xa tâm cụm'};
let db,model,features,clusterNames,current,subset='all',k=2,focus=0,nInit=20,answer=null,preset='',formValues={},requestId=0;
const heading=(title,desc,action='')=>`<div class="page-head"><div><h1>${title}</h1><p>${desc}</p></div>${action}</div>`;
const head=(title,desc='',right='')=>`<div class="card-head"><div><h2>${title}</h2>${desc?`<p>${desc}</p>`:''}</div>${right}</div>`;
const btn=(text,attr,ic='arrow',style='primary')=>`<button class="btn ${style}" ${attr}>${icon(ic)}${text}</button>`;
const select=(id,values,val,label)=>`<div class="select"><select id="${id}" aria-label="${label}">${Object.entries(values).map(([i,n])=>`<option value="${i}" ${val==i?'selected':''}>${n}</option>`).join('')}</select>${icon('down',15)}</div>`;
const chip=(i,name)=>`<span class="chip" style="--color:${colors[i]}">${dot(colors[i])}${name||'Cụm '+i}</span>`;
const card=(name,value,ic,tone,detail='')=>`<div class="card metric"><div><span>${name}</span><strong>${value}</strong>${detail?`<small>${detail}</small>`:''}</div><span class="tile ${tone}">${icon(ic,24)}</span></div>`;
const metrics=arr=>`<div class="metrics">${arr.map(args=>card(...args)).join('')}</div>`;
const notice=(text,kind='info')=>`<div class="notice ${kind}">${icon(kind==='warning'?'alert':'info')}<div>${text}</div></div>`;
const rows=(labels,values)=>labels.map((x,i)=>`<div class="line"><span>${x}</span><strong>${values[i]}</strong></div>`).join('');
const table=(heads,body,hot=-1)=>`<div class="tablebox"><table><thead><tr>${heads.map(v=>`<th>${v}</th>`).join('')}</tr></thead><tbody>${body.map((r,i)=>`<tr class="${hot===i?'hot':''}">${r.map(v=>`<td>${v}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
const mapLegend=(count,star=false)=>`<div class="mapkey">${legend(range(0,count-1,1).map(i=>'Cụm '+i))}<span><i class="diamond"></i>Tâm cụm</span>${star?'<span><b style="color:#b86b00">★</b> Khách mới</span>':''}</div>`;
const dataSeries=(n=nInit,mode='log_scale')=>db.metrics.filter(r=>r.n_init===n&&r.mode===mode);
const allPoints=()=>subset==='all'?Object.values(db.samples).flat():db.samples[subset];
const mapView=(points,key=2,star=null)=>scatter(points,db.experiments[key].centers,db.variance,star,key);
function openBox(title,body,wide=false){
    document.body.appendChild(tip);tip.hidden=true;modal.className=wide?'wide':'';
    modal.innerHTML=`<div class="modal-head"><h2 id="modal-title">${title}</h2><button class="icon-btn" id="close" aria-label="Đóng">${icon('close')}</button></div>${body}`;
    $('#close').onclick=()=>modal.close();
    if(!modal.open)modal.showModal();modal.scrollTop=0;
}
function guide(){
    openBox('Hướng dẫn sử dụng',`<div class="guide">
    <p>Segma phân nhóm khách hàng bán sỉ theo số tiền đã chi trong một năm. Chọn mục bạn muốn xem.</p>
    ${menu.map(([url,title,ic],i)=>`<a href="#${url}">${icon(ic,21)}<div><strong>${title}</strong><p>${['Chọn tập dữ liệu để xem vị trí khách và tỷ lệ từng cụm.','Nhập sáu khoản chi hoặc dùng mẫu. Đọc kết quả cùng các cảnh báo.','Đổi K từ 2 đến 8 và so sánh hồ sơ các cụm trên tập huấn luyện.','Xem Elbow, Silhouette, độ ổn định và kết quả kiểm thử.','Đối chiếu K-Means, Ward và GMM, xem độ ổn định, cây phân cụm và ma trận tương quan.'][i]}</p></div>${icon('next')}</a>`).join('')}
    ${notice('Mỗi khoản dùng đơn vị tiền tệ quy ước (m.u.) của bộ dữ liệu UCI. Đây không phải số tiền tính bằng đồng Việt Nam.')}</div>`);
}
function dashboard(){
    const exp=db.experiments[k],p=exp.profiles[focus];
    const points=db.samples.train.map(([id,x,y])=>[id,x,y,exp.labels[id],null]);

    const score=dataSeries(20)[k-2];
    const tabs=range(2,8,1).map(i=>`<button data-k="${i}" aria-pressed="${k===i}">${i}</button>`).join('');
    const clusterTitle=(p)=>k===2?clusterNames[p.id]:groups[p.median.indexOf(Math.max(...p.median))]+' cao nhất';
    const typical=groups.map((g,i)=>[g,p.median[i],i]).sort((a,b)=>b[1]-a[1]);
    main.innerHTML=heading('So sánh các phân khúc','So sánh các cách chia 308 khách huấn luyện. Thay đổi K tại đây không đổi mô hình gán khách mới.',
    btn('Tải bảng CSV','id="csv"','download','secondary'))+`<section class="card controls"><div><b>Số cụm K</b><div class="switch" aria-label="Chọn số cụm">${tabs}</div></div><span class="sub">Xác thực · 10 seed · n_init = 20 &nbsp; / &nbsp; Silhouette <b>${fmt(score.sil_mean,4)}</b> <span>·</span> ARI <b>${fmt(score.ari_mean,4)}</b></span></section>
    <div class="overview-grid"><section class="card map">${head('Bản đồ phân cụm','308 khách huấn luyện · K = '+k+' · Seed 42','<button class="icon-btn" title="Phóng to" aria-label="Phóng to biểu đồ" id="expand">'+icon('expand')+'</button>')}
        <div class="plot">${mapView(points,k)}</div>${mapLegend(k)}${mapNote()}</section>
    <section class="card select-cluster">${head('Quy mô từng cụm','Chọn cụm để xem hồ sơ bên dưới.')}
        <div class="group-list">${exp.profiles.map(o=>`<button data-focus="${o.id}" style="--color:${colors[o.id]}" aria-pressed="${o.id===focus}"><span>${dot(colors[o.id])}Cụm ${o.id}</span><div class="sizebar"><i style="width:${100*o.n/308}%"></i></div><strong>${o.n}</strong><small>${pct(o.n/308)}</small></button>`).join('')}</div>
        ${k<=4?`<div class="spot" style="--color:${colors[focus]}">${chip(focus)}<h3>${clusterTitle(p)}</h3><p>${k===2?model.profiles[focus].interpretation:'Trung vị chi '+typical[0][0].toLowerCase()+' đạt '+amount(typical[0][1])+' m.u./năm.'}</p><a class="more" href="#phan-khuc" id="go-profile">Xem hồ sơ ${icon('arrow',16)}</a></div>`:''}
        <p class="sub">Mã cụm chỉ có ý nghĩa trong từng phương án K. Khách mới luôn được gán theo K = 2.</p></section></div>
    <section class="card profile">
        ${head('Hồ sơ cụm '+focus+' · '+clusterTitle(p),p.n+' khách huấn luyện · '+pct(p.n/308)+' tập huấn luyện',select('which',Object.fromEntries(exp.profiles.map(o=>[o.id,'Cụm '+o.id])),focus,'Chọn hồ sơ'))}
        <div class="profile-cols">
        <div><h3>Chi tiêu của cụm</h3>${valueSwitch("profile")}<div id="profile-plot">${bars(groups,[p.median],[colors[focus]])}</div></div>
        <div><h3>Kênh khách hàng</h3>${stacked(p.channel,['HoReCa','Bán lẻ'],['#3579b0','#b77d25'])}<p class="sub">HoReCa gồm khách sạn, nhà hàng và quán cà phê.</p></div>
        <div><h3>Khu vực</h3>${stacked(p.region,['Lisbon','Oporto','Khu vực khác'],['#8155ab','#388380','#6e7f96'])}</div>
        </div>
        ${notice(`Hai khoản có trung vị cao nhất là <b>${typical[0][0].toLowerCase()}</b> (${amount(typical[0][1])}) và <b>${typical[1][0].toLowerCase()}</b> (${amount(typical[1][1])}). Kênh và khu vực chỉ dùng để mô tả sau phân cụm.`)}
    </section>
    <section class="card">${head('Đối chiếu các cụm','Trung vị chi tiêu năm trên thang tiền gốc · m.u.')}
        ${table(['Cụm','Số khách',...groups],exp.profiles.map(o=>[chip(o.id),o.n,...o.median.map(amount)]),focus)}
    <p class="sub">Silhouette trên tập xác thực và ARI ở đầu trang là trung bình của thí nghiệm 10 seed với n_init = 20. Hồ sơ từng cụm trên trang này dùng seed 42.</p></section>`;
    $$('[data-k]').forEach(b=>b.onclick=()=>{k=+b.dataset.k;focus=0;dashboard()});
    $$('[data-focus]').forEach(b=>b.onclick=()=>{focus=+b.dataset.focus;dashboard();if(innerWidth<881)$('.profile').scrollIntoView({block:'start',behavior:'smooth'})});
    if($('#go-profile'))$('#go-profile').onclick=e=>{e.preventDefault();$('.profile').scrollIntoView({block:'start',behavior:'smooth'})};
    $('#which').onchange=e=>{focus=+e.target.value;dashboard()};
    $('#expand').onclick=()=>openBox('Tập huấn luyện · K = '+k,mapView(points,k)+mapLegend(k)+mapNote(),true);
    bindSwitch('profile',isShare=>{ $('#profile-plot').innerHTML=bars(groups,[isShare?p.share.map(v=>v*100):p.median],[colors[focus]],isShare?percentLabel:amount) });
    $('#csv').onclick=()=>{
        const data=[['K','Mã cụm','Số khách',...groups,'HoReCa','Bán lẻ','Lisbon','Oporto','Khác'], ...exp.profiles.map(p=>[k,p.id,p.n,...p.median,...p.channel,...p.region])];
        const url=URL.createObjectURL(new Blob(['\ufeff'+data.map(r=>r.join(',')).join('\r\n')],{type:'text/csv;charset=utf-8'}));
        const a=document.createElement('a');a.href=url;a.download='Ho_so_K'+k+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),1500);
    };
}

function evaluation(){
    const t=db.test, vals=dataSeries(), raw=dataSeries(nInit,'raw');
    const get=key=>vals.map(r=>r[key]);
    const line=(title,desc,series,labels,d,cs)=>`<section class="card linechart">${head(title,desc)}${curve(series,labels,d,cs)}</section>`;
    const setting=select('init',Object.fromEntries([1,10,20].map(i=>[i,'n_init = '+i])),nInit,'Số lần khởi tạo');
    main.innerHTML=heading('Đánh giá mô hình','Đối chiếu kết quả chọn K với lần kiểm thử cuối. <a class="compare-link" href="#doi-chung">So sánh với Ward và GMM →</a>',
         btn('Thẻ mô hình','id="model-card"','book','secondary'))+
        metrics([['Lượt thử chọn K',db.metrics.length*10,'graph','violet'],['Seed mỗi cấu hình',10,'layers','blue'],['Silhouette kiểm thử',fmt(t.comparisons[2].silhouette_common,4),'chart','mint'],['Khách kiểm thử',t.samples,'users','amber']])
        +`<section class="card controls"><div><b>Thí nghiệm chọn K</b>${setting}</div><span class="sub">Trung bình 10 seed · 45 cặp seed cho mỗi cấu hình</span></section>
        ${selectionPanel()}<div class="two">
        ${line('Elbow · Inertia','Độ phân tán trong cụm trên tập huấn luyện.',[get('inertia_mean')],['Tổng bình phương khoảng cách'],1)}
        ${line('Silhouette','Độ tách biệt giữa các cụm trên tập xác thực.',[get('sil_mean')],['Sau log1p và chuẩn hóa'],4,[colors[1]])}
        ${line('Tác động của tiền xử lý','Cùng chấm nhãn trên hệ tọa độ đã chuẩn hóa.',[get('ref_mean'),raw.map(r=>r.ref_mean)],['Log1p + chuẩn hóa','Dữ liệu gốc'],4,[colors[0],colors[2]])}
        ${line('Độ ổn định qua các seed','ARI càng gần 1, phân nhóm càng nhất quán.',[1,10,20].map(n=>dataSeries(n).map(r=>r.ari_mean)),['n_init = 1','n_init = 10','n_init = 20'],4,[colors[2],colors[1],colors[0]])}</div>
        <section class="card">
        ${head('So sánh 7 phương án','Sau log1p và chuẩn hóa · n_init = '+nInit+' · Trung bình và độ lệch chuẩn qua 10 seed')}
        ${table(['K','Inertia (Train)','Silhouette (Validation)','ARI trung bình','ARI thấp nhất','Cụm nhỏ nhất¹'],vals.map(r=>[r.k,fmt(r.inertia_mean,2),
            fmt(r.sil_mean,4)+' ± '+fmt(r.sil_sd,4),fmt(r.ari_mean,4),fmt(r.ari_min,4),r.val_min]),0)}
        <p class="sub">¹ Số khách ít nhất trong một cụm trên tập xác thực qua 10 lượt. Dòng tô màu ứng với K đã chọn.</p>
        ${notice('Khi tăng K, Inertia giảm dần. ARI có thể tăng hoặc giảm. Ví dụ với n_init = 20, ARI tại K = 4 cao hơn K = 3. Trong dải đã thử ở cấu hình này, K = 2 đạt Silhouette xác thực và ARI cao nhất.')}
        </section>
        <section class="card">${head('Kết quả kiểm thử cuối','66 khách được giữ riêng · Không dùng để chọn tham số')}
        ${table(['Phương án','Silhouette cùng thang đo','Silhouette thang riêng','Số khách mỗi nhóm'],t.comparisons.map((r,i)=>[['K = 2 · Dữ liệu gốc','K = 2 · Mặc định sau xử lý','K = 2 · Mô hình cuối'][i],fmt(r.silhouette_common,4),fmt(r.silhouette_native,4),r.sizes.join(' / ')]),2)}
        <p class="sub">Mô hình cuối có cùng điểm Silhouette với K-Means mặc định sau tiền xử lý. Mã cụm có thể đảo thứ tự giữa các lượt. Điểm 0,2671 cho thấy vẫn còn khách khó phân biệt giữa hai nhóm.</p></section>
        <div class="two"><section class="card">${head('Hồ sơ cần xem lại','Các trường hợp có thể chồng lấn.')}
        ${rows(['Gần ranh giới','Xa tâm cụm','Ngoài khoảng huấn luyện','Silhouette âm'],[t.near,t.far,t.outside,t.negative].map(n=>n+' khách'))}
        <p class="sub">Không có nhãn đúng để tính Accuracy. Silhouette âm gợi ý xem lại hồ sơ, chưa đủ để kết luận gán sai.</p></section>
        <section class="card">${head('Đánh giá từng cụm','Kết quả riêng trên tập kiểm thử.')}
        ${table(['Cụm','Khách','Silhouette','Gần biên','Xa tâm'],db.groups.map(g=>[g.cluster,g.n,fmt(g.mean_silhouette,4),g.near,g.far]))}
        <p class="sub">Gần biên khi hai khoảng cách chênh lệch không quá 10% so với khoảng cách lớn hơn. Xa tâm khi vượt phân vị 95% của cụm trên tập huấn luyện.</p></section></div>
        ${ratioPanel()}<section class="card model-info">${head('Thẻ mô hình','K-Means · Phiên bản '+t.config.version)}<div id="model-content">${modelCard()}</div></section>`;
    bindRatio();
    $('#init').onchange=e=>{nInit=+e.target.value;evaluation()};
    $('#model-card').onclick=()=>openBox('Thẻ mô hình · '+t.config.version,modelCard());
}

function modelCard(){
    return `<div class="model-body">${rows(['Nguồn dữ liệu','Huấn luyện / Xác thực / Kiểm thử','Tham số','Xử lý dữ liệu','Ngưỡng xa tâm cụm 0 / 1'],['UCI Wholesale Customers · CC BY 4.0','308 / 66 / 66','K = 2 · n_init = 20 · seed = 42','log1p → StandardScaler → K-Means',Object.values(model.profiles).map(x=>fmt(x.far_threshold,4)).join(' / ')])}
    <h3>Phạm vi</h3><p>Phân nhóm khách hàng bán sỉ theo sáu khoản chi năm, hỗ trợ khảo sát danh mục hàng và lịch giao. PCA chỉ dùng để vẽ. Kênh và khu vực chỉ mô tả nhóm.</p>
    <h3>Giới hạn</h3><p>Dữ liệu đến từ một nhà phân phối. Cần đánh giá lại khi đổi thị trường, kỳ tổng hợp hoặc đơn vị tiền. Khoảng cách đến tâm không phải xác suất. Không dùng cụm để xếp hạng hoặc từ chối khách.</p>
    <p>Cardoso, M. (2013). <a href="https://doi.org/10.24432/C5030X" target="_blank" rel="noopener">Wholesale customers ↗</a>. UCI Machine Learning Repository.</p></div>`;
}
function render(){
    if(!db||!model)return;
    ++requestId;tip.hidden=true;document.body.dataset.page=location.hash.slice(1)||'tong-quan';
    const i=menu.findIndex(([url])=>url===location.hash.slice(1));
    current=i<0?0:i;
    if(modal.open)modal.close();
    document.title=menu[current][1]+' · Segma';
    $('#nav').innerHTML=menu.map(([link,name,ic],index)=>`<a href="#${link}" ${index===current?'aria-current="page"':''}>${icon(ic)}${name}</a>`).join('');
    [overview,analysisPage,dashboard,evaluation,comparisonPage][current]();
}
async function api(url,opts={}){
    let res;
    try{res=await fetch(url,{...opts,signal:AbortSignal.timeout(15000)})}
    catch{throw Error('Không kết nối được với API. Kiểm tra cửa sổ máy chủ rồi thử lại.')}
    const json=await res.json();
    if(!res.ok){
        const errors=json.detail;
        throw Error(Array.isArray(errors)?errors.map(e=>e.field+' · '+e.message).join(' '):errors||'Không thể xử lý yêu cầu.');
    }
    return json;
}
async function start(){
    try{
        [db,model]=await Promise.all([api('/api/dashboard'),api('/api/model')]);
        features=model.features;
        clusterNames=Object.values(model.profiles).map(p=>p.name);
        $('#status').className='health online';$('#status').textContent='Đã kết nối';
        render();
    }catch(err){
        $('#status').className='health offline';$('#status').textContent='Chưa kết nối';
        main.innerHTML=`<section class="card loading"><h2>Không tải được dữ liệu</h2><p id="cause"></p>${btn('Thử lại','id="retry"','reset')}</section>`;
        $('#cause').textContent=err.message;
        $('#retry').onclick=start;
    }
}
$('#guide').innerHTML=icon('help',19)+'<span>Hướng dẫn</span>';$('#guide').onclick=guide;
modal.addEventListener('click',e=>{
    if(e.target.closest('a'))modal.close();
    if(e.target===modal){
        const r=modal.getBoundingClientRect();
        if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)modal.close();
    }
});
document.addEventListener('pointermove',e=>{
    const node=e.target.closest('[data-tip]');
    if(!node){tip.hidden=true;return}
    const parent=modal.open?modal:document.body;
    if(tip.parentElement!==parent)parent.appendChild(tip);
    tip.hidden=false;tip.textContent=node.dataset.tip;
    tip.style.left=Math.max(5,Math.min(e.clientX+12,innerWidth-tip.offsetWidth-10))+'px';
    tip.style.top=Math.max(6,Math.min(innerHeight-tip.offsetHeight-6,e.clientY<tip.offsetHeight+15?e.clientY+15:e.clientY-tip.offsetHeight-12))+'px';
});
modal.addEventListener('close',()=>{tip.hidden=true;document.body.appendChild(tip)});
window.addEventListener('scroll',()=>tip.hidden=true,{passive:true});
window.addEventListener('hashchange',()=>{render();window.scrollTo(0,0);main.focus({preventScroll:true})});
window.matchMedia('(max-width:619px)').addEventListener('change',render);

// Làm mới trạng thái kết nối, không gửi các khoản chi của người dùng.
async function ping(){
    if(document.hidden||!db)return;
    const ok=await api('/health').then(v=>v.status==='ok').catch(()=>false);
    $('#status').className='health '+(ok?'online':'offline');
    $('#status').textContent=ok?'Đã kết nối':'Mất kết nối';
}
setInterval(ping,30000);
document.addEventListener('visibilitychange',ping);

const percentLabel=x=>fmt(x,1)+'%';
const training=()=>db.experiments[2].profiles;
const mapNote=(example=false)=>`<p class="sub map-note">PCA giữ ${pct(sum(db.variance),2)} phương sai. Mô hình đo khoảng cách trên đủ 6 chiều, nên tâm gần nhất trên hình có thể khác. ${example?'<button type="button" class="example-link" id="example-pca">Xem ví dụ từ tập huấn luyện</button>':''}</p>`;
const valueSwitch=id=>`<div class="switch measure" id="${id}-unit"><button aria-pressed="true">Trung vị (m.u.)</button><button aria-pressed="false">Tỷ trọng TB (%)</button></div>`;
function bindSwitch(id,draw){
    const buttons=$$('#'+id+'-unit button');
    buttons.forEach((b,i)=>b.onclick=()=>{
        buttons.forEach(x=>x.setAttribute('aria-pressed',x===b));
        draw(i===1);
    });
}
const viewProfiles=i=>`<a class="more" href="#phan-khuc" data-train="${i}">Xem hồ sơ trên tập huấn luyện ${icon('arrow',16)}</a>`;
document.addEventListener('click',e=>{
    const a=e.target.closest('[data-train]');
    if(a){k=2;focus=+a.dataset.train}
});
function overview(){
    const points=allPoints(),total=points.length,ps=training();
    const counts=ps.map(p=>points.filter(v=>v[3]===p.id).length);
    const filter=Object.fromEntries(Object.entries(sets).map(([key,v])=>[key,v+' ('+(key==='all'?sum(Object.values(db.samples).map(a=>a.length)):db.samples[key].length)+')']));
    const text=[`Tạp hóa chiếm trung bình ${pct(ps[0].share[2])} ngân sách năm.`,`Đồ tươi chiếm trung bình ${pct(ps[1].share[0])} ngân sách năm.`];
    main.innerHTML=`<section class="cover"><div><div class="kicker">Sổ phân tích &nbsp; / &nbsp; Wholesale Customers</div>
       <h1>Phân khúc khách&nbsp;hàng bán&nbsp;sỉ</h1>
       <p>K-Means chia 440 khách hàng thành hai nhóm dựa trên mức chi trong năm cho sáu nhóm hàng.</p>
       <a class="btn primary" href="#phan-tich">Phân tích khách mới ${icon('arrow',19)}</a></div>
       <img src="/static/market.svg" alt="Xe giao hàng trước kho bán sỉ"></section>
    <section class="spread"><div class="scope-row"><h2>Bản đồ khách hàng</h2><div class="control">${select('subset',filter,subset,'Tập dữ liệu cho bản đồ và cơ cấu')}<button class="icon-btn" id="expand" aria-label="Phóng to bản đồ" title="Phóng to">${icon('expand')}</button></div></div>
    <div class="overview-grid"><div class="map">
      <div class="plot">${mapView(points)}</div>${mapLegend(2)}${mapNote(true)}</div>
      <div class="distribution"><div class="dist-head"><h2>Cơ cấu khách hàng</h2><span>${total} khách</span></div>
      <div class="stack">${counts.map((v,i)=>`<i style="width:${100*v/total}%;background:${colors[i]}"></i>`).join('')}</div>
      ${counts.map((v,i)=>`<button class="entry" data-group="${i}" style="--color:${colors[i]}"><span class="entry-name"><small>${dot(colors[i])} Cụm ${i}</small><strong>${clusterNames[i]}</strong></span><span class="entry-val">${v} <small>${pct(v/total)}</small></span>${icon('next',17)}</button>`).join('')}
      <p class="sub">Chọn một cụm để xem đặc điểm. Số khách ở đây và trên bản đồ cùng thay đổi theo bộ lọc.</p>
      <a class="more" id="compare" href="#phan-khuc">So sánh các phương án K ${icon('arrow',17)}</a></div></div></section>
    <section class="card compare-home">${head('Hai nhóm chi tiêu khác nhau thế nào?','Hồ sơ cố định từ 308 khách huấn luyện · 130 khách cụm 0 và 178 khách cụm 1',valueSwitch('home'))}
      <div class="overview-grid"><div>${legend(clusterNames)}<div id="home-plot">${bars(groups,ps.map(p=>p.median))}</div></div>
      <div class="reading"><h3>Cách đọc biểu đồ</h3>
      <p id="interpret">Trung vị là mức ở giữa sau khi sắp xếp chi tiêu từng mặt hàng. Các mức này có thể thuộc những khách khác nhau.</p>
      <p>${text[0]} ${text[1]}</p>
      <p>Đơn vị m.u. là đơn vị tiền quy ước của bộ dữ liệu UCI. Mỗi khoản được tính cho một năm.</p>
      <a class="more" href="#danh-gia">Vì sao chọn hai cụm? ${icon('arrow',16)}</a></div></div></section>`;
    $('#example-pca').onclick=explainProjection;
    $('#subset').onchange=e=>{subset=e.target.value;overview();$('#subset').focus({preventScroll:true})};
    $('#expand').onclick=()=>openBox(filter[subset]+' · K = 2',mapView(points)+mapLegend(2)+mapNote(),true);
    $$('.entry').forEach(b=>b.onclick=()=>{
        const i=+b.dataset.group,p=ps[i];
        openBox('Cụm '+i+' · '+clusterNames[i],`<div class="model-body">${rows([sets[subset]+' · Cụm '+i,'Tỷ lệ trong tập đang xem'],[counts[i]+' / '+total+' khách',pct(counts[i]/total)])}
        <h3>Đặc điểm từ ${p.n} khách huấn luyện</h3><p>${text[i]} ${pct(p.channel[1-i]/p.n)} khách thuộc kênh ${i?'HoReCa (khách sạn, nhà hàng và dịch vụ ăn uống)':'bán lẻ'}.</p>
        <p>${model.profiles[i].interpretation}</p>${viewProfiles(i)}</div>`);
    });
    $('#compare').onclick=()=>{k=2;focus=0};
    bindSwitch('home',share=>{
        $('#home-plot').innerHTML=bars(groups,ps.map(p=>share?p.share.map(v=>100*v):p.median),colors,share?percentLabel:amount);
        $('#interpret').textContent=share?'Với mỗi khách, chia từng khoản cho tổng chi năm. Lấy trung bình các tỷ lệ của khách trong cùng cụm. Mỗi khách có trọng số bằng nhau.':'Trung vị là mức ở giữa sau khi sắp xếp chi tiêu từng mặt hàng. Các mức này có thể thuộc những khách khác nhau.';
    });
}

function selectionPanel(){
    const [a,b]=dataSeries(20);
    return `<div class="conclusion"><div><div class="kicker">Mô hình đã chọn · n_init = 20</div><h2>Vì sao chọn K = 2?</h2></div>
    <div><p>Thêm cụm thứ ba giúp Inertia giảm ${pct(1-b.inertia_mean/a.inertia_mean)}, nhưng Silhouette xác thực giảm từ <b>${fmt(a.sil_mean,4)}</b> xuống <b>${fmt(b.sil_mean,4)}</b>. ARI trung bình cũng giảm từ ${fmt(a.ari_mean,4)} xuống ${fmt(b.ari_mean,4)}.</p>
    <p>ARI = 1 cho biết cách chia nhóm trùng nhau qua 10 seed trên cùng tập xác thực. Chỉ số này không đo độ chính xác hay độ ổn định khi đổi mẫu dữ liệu.</p></div></div>`;
}
function ratioPanel(){
    return `<section class="card">${head('Nếu khách chỉ chi bằng một phần tư?','Thử với khách mẫu “Tạp hóa và sữa”. Giảm đều cả sáu khoản giữ nguyên tỷ trọng từng mặt hàng.',btn('Thử hai mức chi','id="scale-demo"','reset','secondary'))}
        <div id="scale-result" aria-live="polite"></div><p class="sub">Thử nghiệm phụ dùng K-Means trên sáu tỷ trọng, K = 2, n_init = 20. Hai nhóm A và B có ${db.shareExperiment.sizes.join(' và ')} khách huấn luyện. Tên nhóm chỉ có ý nghĩa trong từng mô hình. Thử nghiệm này giữ nguyên mô hình đang phục vụ khách mới.</p></section>`;
}
const postSegment=x=>api('/api/segment',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(x)});
function bindRatio(){
    const b=$('#scale-demo'),out=$('#scale-result');
    b.onclick=async()=>{
        b.disabled=true;out.textContent='Đang tính…';
        const x=db.examples.tap_hoa, inputs=[x,Object.fromEntries(Object.entries(x).map(([f,v])=>[f,v/4]))];
        try{
            const res=await Promise.all(inputs.map(postSegment));
            out.innerHTML=table(['Mức chi','Tổng năm','Tỷ trọng tạp hóa','Mô hình đang dùng','Mô hình tỷ trọng'],inputs.map((o,i)=>{
                const total=sum(Object.values(o));
                const d=db.shareExperiment.centers.map(c=>Math.hypot(...features.map((f,j)=>o[f]/total-c[j])));
                return [i?'Một phần tư':'Ban đầu',amount(total),pct(o.Grocery/total,2),chip(res[i].cluster),'Nhóm '+(d[0]<=d[1]?'A':'B')];
            }))+notice('Tỷ trọng giữ nguyên, nhưng mô hình chính đổi cụm. Sáu số tiền sau log1p và chuẩn hóa vẫn mang thông tin về quy mô mua hàng. Nếu chỉ quan tâm cơ cấu giỏ hàng, có thể khảo sát mô hình tỷ trọng.');
        }catch(err){out.textContent=err.message}finally{b.disabled=false}
    };
}


// Dấu chấm chỉ phân tách hàng nghìn. Giữ văn bản đang nhập đến khi rời ô.
function parseMoney(raw){
    const s=raw.trim();
    if(!/^(?:\d+|[1-9]\d{0,2}(?:\.\d{3})+)(?:,\d{1,2})?$/.test(s))return null;
    const n=Number(s.replaceAll('.','').replace(',','.'));
    return n<=999999999999? n:null;
}
function analysisPage(){
    main.innerHTML=heading('Phân tích khách hàng','Gán khách vào cụm gần nhất bằng sáu khoản chi trong một năm.',btn('Nhập lại','id="reset"','reset','secondary'))+
    `<div class="samples"><b>Thử hồ sơ mẫu</b><div>${Object.entries(sampleNames).map(([key,v])=>`<button data-example="${key}" aria-pressed="${preset===key}">${v}</button>`).join('')}</div></div>
    <div class="analysis-grid"><form id="ledger" novalidate><div class="bill-title"><h2>Phiếu chi năm</h2><span>Đơn vị &nbsp; m.u.</span></div>
    <p class="sub" id="money-guide">Nhập 4800 hoặc 4.800 cho bốn nghìn tám trăm. Dùng dấu phẩy cho phần lẻ, ví dụ 4.800,50.</p>
    <div class="money headings"><span>Nhóm hàng</span><span>Số tiền</span><span>Tỷ trọng</span></div>
    ${features.map((f,i)=>`<div class="money"><label for="${f}">${groups[i]}<small id="train-${i}">${model.ranges[f].map(amount).join(' – ')}</small></label>
    <input type="text" inputmode="decimal" name="${f}" id="${f}" placeholder="0" autocomplete="off" aria-describedby="money-guide train-${i} err-${i}"><output id="part-${i}">—</output><small id="err-${i}" class="err"></small></div>`).join('')}
    <div class="total"><b>Tổng chi năm</b><strong id="total">—</strong></div>
    <small class="sub">Các khoảng dưới tên mặt hàng là mức thấp nhất và cao nhất trên tập huấn luyện. Điền 0 nếu khách không mua.</small>
    <div id="problem" role="alert"></div>${btn('Phân tích khách','id="submit" type="submit"','arrow')}</form>
    <section id="result" aria-live="polite"></section></div><div id="details"></div>`;
    const fields=features.map(f=>$('#'+f)),problem=$('#problem');
    function showInputs(){
        fields.forEach(el=>el.value=formValues[el.name]??'');
        $$('[data-example]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.example===preset));
        validate();
    }
    function validate(full=false){
        const vals=fields.map(el=>parseMoney(el.value));
        const valid=vals.every(n=>n!==null),total=valid?sum(vals):0;
        fields.forEach((el,i)=>{
            const fail=vals[i]===null&&(full||!!el.value.trim());
            $('#err-'+i).textContent=fail?(!el.value.trim()?'Cần nhập khoản này.':el.value.trim().startsWith('-')?'Số tiền phải từ 0 trở lên.':'Nhập đúng dạng 4.800,50, tối đa 12 chữ số nguyên.'):'';
            el.setAttribute('aria-invalid',!!fail);
            $('#part-'+i).textContent=total?pct(vals[i]/total):'—';
        });
        $('#total').textContent=valid?amount(total)+' m.u.':'—';
        problem.textContent=valid&&!total?'Cần ít nhất một khoản chi lớn hơn 0.':full&&!valid?'Kiểm tra lại những ô được đánh dấu.':'';
        return total>0?Object.fromEntries(features.map((f,i)=>[f,vals[i]])):null;
    }
    function clearResult(){
        ++requestId;answer=null;$('#submit').disabled=false;showResult();
    }
    fields.forEach(el=>{
        el.oninput=()=>{
            formValues[el.name]=el.value;preset='';
            $$('[data-example]').forEach(b=>b.setAttribute('aria-pressed','false'));
            if(answer||$('#submit').disabled)clearResult();else problem.textContent='';
            validate();
        };
        el.onblur=()=>{
            const n=parseMoney(el.value);
            if(n!==null)formValues[el.name]=el.value=amount(n);
        };
    });
    $('#reset').onclick=()=>{formValues={};preset='';showInputs();clearResult();fields[0].focus()};
    $$('[data-example]').forEach(b=>b.onclick=()=>{
        preset=b.dataset.example;
        formValues=Object.fromEntries(features.map(f=>[f,amount(db.examples[preset][f])]));
        showInputs();$('#ledger').requestSubmit();
    });
    $('#ledger').onsubmit=async e=>{
        e.preventDefault();
        const input=validate(true);
        if(!input){fields.find(el=>el.getAttribute('aria-invalid')==='true')?.focus();return}
        const id=++requestId;
        $('#submit').disabled=true;answer=null;$('#details').innerHTML='';$('#result').textContent='Đang đo khoảng cách tới hai tâm…';
        try{
            const res=await postSegment(input);
            if(id!==requestId)return;
            answer={...res,input};showResult();
            if(innerWidth<=880)$('#result').scrollIntoView({block:'start'});
        }catch(err){if(id===requestId){showResult();problem.textContent=err.message}}
        finally{if(id===requestId)$('#submit').disabled=false}
    };
    showInputs();showResult();
}
function showResult(){
    const r=$('#result'),d=$('#details'),a=answer;
    d.innerHTML='';
    if(!a){
        r.innerHTML=`<div class="empty"><div class="kicker">Cách đọc kết quả</div>
        <h2>Khách gần nhóm nào hơn?</h2><p>Chọn một mẫu ở trên hoặc nhập đủ sáu khoản chi. Hệ thống sẽ so sánh khoảng cách tới hai tâm cụm.</p>
        ${training().map((p,i)=>`<div class="preview">${chip(i)}<h3>${clusterNames[i]}</h3><p>${i?'Khoảng '+pct(p.share[0])+' chi tiêu dành cho đồ tươi.':'Khoảng '+pct(p.share[1]+p.share[2])+' chi tiêu dành cho sữa và tạp hóa.'}</p></div>`).join('')}
        <p class="sub">Tỷ trọng trung bình của khách huấn luyện. Kênh bán hàng và khu vực không tham gia tính khoảng cách.</p></div>`;
        return;
    }
    const cid=a.cluster,dist=cid?[a.second_distance,a.distance]:[a.distance,a.second_distance];
    const review=a.status==='review',boundary=a.status==='boundary';
    const title=review?'Cần kiểm tra lại hồ sơ':boundary?'Khách gần ranh giới':a.name;
    const intro=review?'Có dấu hiệu khác thường. Tạm hoãn gợi ý bán hàng và kiểm tra số liệu, đơn vị cùng kỳ tổng hợp.':boundary?'Hai khoảng cách chênh không quá 10%. Đối chiếu cả hai cụm ở bảng dưới trước khi tư vấn.':a.profile.interpretation;
    const top=features.map((f,i)=>[groups[i],a.input[f]]).sort((x,y)=>y[1]-x[1])[0];
    r.innerHTML=`<div class="verdict ${a.status}"><div class="kicker">${a.status==='typical'?'Kết quả phân nhóm':'Lưu ý khi phân nhóm'} &nbsp; / &nbsp; K = 2</div>
        <h2>${title}</h2><div class="closest">${chip(cid)} ${a.status==='typical'?'· Tâm gần nhất':'Gần nhất · '+a.name}</div>
        <p>${intro}</p></div>
        ${a.outside_train.length?notice('Ngoài khoảng huấn luyện ở '+a.outside_train.map(f=>groups[features.indexOf(f)].toLowerCase()).join(', ')+'.','warning'):''}
        ${a.far_from_center?notice('Khoảng cách '+fmt(a.distance,4)+' vượt ngưỡng P95 của cụm '+cid+' ('+fmt(a.profile.far_threshold,4)+').','warning'):''}
        ${review&&a.near_boundary?notice('Khách cũng nằm gần ranh giới hai cụm.','warning'):''}
        <h3>Khoảng cách tới từng tâm</h3>
        <div class="distances">${dist.map((v,i)=>`<div>${chip(i)}<div class="sizebar"><i style="width:${100*v/a.second_distance}%;background:${colors[i]}"></i></div><b>${fmt(v,4)}</b></div>`).join('')}</div>
        <p class="sub">Thanh ngắn hơn biểu thị tâm gần hơn. Chênh lệch tương đối là <b>${pct(a.relative_gap,2)}</b>. Đây là khoảng cách hình học, không phải xác suất.</p>
        ${btn('Xem quá trình tính toán','id="calc"','book','secondary')}
        <div class="receipt-end"><b>Khoản chi lớn nhất</b><p>${top[0]} · ${amount(top[1])} m.u. · ${pct(top[1]/sum(Object.values(a.input)))} tổng chi năm.</p>
        <a href="#phan-tich" class="more" id="down-to-table">Đối chiếu cả hai cụm ${icon('down',16)}</a></div>`;
    d.innerHTML=`<section class="card">${head('Đối chiếu với hai cụm','Mức chi năm của khách và trung vị trên tập huấn luyện · m.u.',valueSwitch('result'))}
        <div id="compare-input"></div><p id="compare-hint" class="sub"></p></section>
        <section class="card">${head('Vị trí của khách trên bản đồ','So với 308 khách huấn luyện · K = 2')}
        <div class="map result-map">${mapView(db.samples.train,2,a.pca)}${mapLegend(2,true)}${mapNote()}</div></section>`;
    const compare=share=>{
        const value=(n)=>share?pct(n):amount(n),total=sum(Object.values(a.input));
        $('#compare-input').innerHTML=table(['Nhóm hàng','Khách vừa nhập',...clusterNames.map((name,i)=>chip(i)+' · '+name)],features.map((f,i)=>[groups[i],'<b>'+value(share?a.input[f]/total:a.input[f])+'</b>',...training().map(p=>value(share?p.share[i]:p.median[i]))]));
        $('#compare-hint').textContent=share?'Mỗi cột cụm lấy trung bình tỷ trọng của từng khách. Hai cột này chỉ dùng để mô tả.':'Mô hình tính khoảng cách tới tâm sau khi biến đổi dữ liệu. Các trung vị ở đây giúp đọc kết quả trên thang tiền gốc.';
        $('#details .card-head p').textContent=share?'Tỷ trọng của khách và tỷ trọng trung bình trên tập huấn luyện · %':'Mức chi năm của khách và trung vị trên tập huấn luyện · m.u.';
    };
    compare(false);bindSwitch('result',compare);
    $('#calc').onclick=()=>calculation(a,dist);
    $('#down-to-table').onclick=e=>{e.preventDefault();d.scrollIntoView({block:'start'})};
}


function calculation(a,dist){
    const c=a.calculation,f=n=>fmt(n,4);
    const step=c.squared_terms.map(z=>sum(z));
    openBox('Quá trình gán cụm',`<div class="model-body computation">
    <h3>1. Đổi thang đo từng khoản</h3>
    <p>Với số tiền x, lấy y = ln(1 + x), rồi chuẩn hóa z = (y − μ) / σ. Trung bình μ và độ lệch chuẩn σ được học trên 308 khách huấn luyện sau bước log1p.</p>
    ${table(['Nhóm hàng','x (m.u.)','y = log1p(x)','μ','σ','z'],features.map((key,i)=>[groups[i],amount(a.input[key]),...[c.log_value,c.mean,c.std,c.standardized].map(l=>f(l[i]))]))}
    <h3>2. Đo khoảng cách Euclid trong 6 chiều</h3>
    <p>Với mỗi mặt hàng, lấy z trừ tọa độ tương ứng của tâm rồi bình phương. Cộng sáu số trong mỗi cột cuối và lấy căn bậc hai.</p>
    ${table(['Nhóm hàng','z','Tâm 0','Tâm 1','(z − tâm 0)²','(z − tâm 1)²'],groups.map((g,i)=>[g,...[c.standardized,...c.centers,...c.squared_terms].map(l=>f(l[i]))]))}
    ${rows(['Đến tâm 0','Đến tâm 1'],step.map((n,i)=>'√'+f(n)+' ≈ '+f(dist[i])))}
    <h3>3. Chọn tâm gần nhất</h3>
    <p>Tâm ${a.cluster} gần nhất. Chênh lệch tương đối = (${f(a.second_distance)} − ${f(a.distance)}) / ${f(a.second_distance)} ≈ <b>${pct(a.relative_gap,2)}</b>.</p>
    <p>Chênh lệch ≤ 10% báo gần ranh giới. Khoảng cách tới tâm gần nhất vượt phân vị 95% của cụm đó (${f(a.profile.far_threshold)}) báo xa tâm. Số hiển thị được làm tròn sau khi tính.</p>
    </div>`,true);
}

function explainProjection(){
    const ps=db.samples.train,centers=db.experiments[2].centers;
    const projected=p=>centers.map(c=>Math.hypot(p[1]-c[0],p[2]-c[1]));
    const closest=ds=>ds.indexOf(Math.min(...ds));
    const cases=ps.filter(p=>closest(projected(p))!==p[3]);
    if(!cases.length){openBox('Phép chiếu PCA',mapNote());return}
    const row=cases[0],two=projected(row),six=db.distances[row[0]];
    openBox('Khách #'+row[0]+' · Vì sao hình dễ gây nhầm?',`<div class="model-body">
      <p>Trong ${ps.length} khách huấn luyện, có ${cases.length} khách có tâm gần nhất thay đổi khi chiếu xuống hai chiều. Hình phóng to vùng quanh hai tâm với cùng tỷ lệ trên hai trục. Các nét đứt nối khách #${row[0]} với hình chiếu của từng tâm.</p>
      <div class="projection">${scatter(ps,centers,db.variance,null,2,row)}${mapLegend(2)}</div>
      ${table(['Khoảng cách','Tâm 0','Tâm 1','Gần nhất'],[two,six].map((ds,i)=>[i?'6 chiều · Gán cụm':'2 chiều · PCA',...ds.map(d=>fmt(d,4)),chip(closest(ds))]),1)}
      ${notice('Trên hình, tâm '+closest(two)+' gần hơn một chút. Khi xét đủ sáu chiều, tâm '+closest(six)+' gần hơn. Mô hình gán khách vào cụm '+closest(six)+'. PCA chỉ hỗ trợ quan sát và giữ '+pct(sum(db.variance),2)+' phương sai.')}
    </div>`,true);
}
start();

