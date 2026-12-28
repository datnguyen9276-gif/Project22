'use strict';
// Thí nghiệm ngoại tuyến. Không lấy nhãn Test và không thay đổi API gán khách.
let comparisonCache, comparePart='validation', differingOnly=false;
const compNames={train:'Huấn luyện',validation:'Xác thực'};
async function comparisonPage(){
    const ticket=requestId;
    main.innerHTML='<div class="loading">Đang mở bảng đối chứng…</div>';
    try{
        const c=comparisonCache||await api('/static/comparison.json',{cache:'no-cache'});
        if(ticket!==requestId)return;
        if(c.model_sha!==db.model_sha||c.features.join()!==features.join())
            throw Error('Dữ liệu đối chứng khác phiên bản của mô hình. Hãy kiểm tra lại gói dự án.');
        comparisonCache=c;
        const control=`<div class="switch" aria-label="Tập dữ liệu đối chứng">${['validation','train'].map(p=>
           `<button data-split="${p}" aria-pressed="${comparePart===p}">${compNames[p]} (${c.points[p].length})</button>`).join('')}</div>`;
        main.innerHTML=heading('Đối chứng ba thuật toán','Giữ K = 2 và cùng sáu khoản chi sau log1p và chuẩn hóa. Mô hình gán khách mới vẫn là K-Means.',control)+
          `<div class="study">
          <div class="study-links"><a href="#scores" data-anchor="scores">Chỉ số</a><a href="#assignments" data-anchor="assignments">Khách đổi nhóm</a><a href="#robustness" data-anchor="robustness">Độ ổn định</a><a href="#ward" data-anchor="ward">Cây Ward</a><a href="#matrix" data-anchor="matrix">Tương quan</a></div>
          <div id="comparison-panel"></div>
          ${stabilitySection(c)}
          <section class="card" id="ward">${head('Cây phân cụm Ward','308 khách huấn luyện · Rút gọn thành 12 nhánh con',btn('Phóng to','id="zoom-ward"','expand','secondary'))}
          <div class="ward-frame">${wardChart(c)}</div>${wardLegend(c)}
          <p class="sub">Đọc từ dưới lên. Mỗi số dưới cây là số khách trong một nhánh. Đường ngang càng cao thì việc gộp hai nhánh càng làm tăng độ phân tán trong cụm.</p>
          ${notice(`Hai lần gộp cuối ở độ cao <b>${fmt(c.ward.previous,2)}</b> và <b>${fmt(c.ward.last,2)}</b>. Cắt giữa hai mức này tại ${fmt(c.ward.cut,2)} sẽ đi qua hai nhánh. Đây là cách minh họa K = 2 đã cố định.`)}
          </section>
          ${correlationSection(c)}
          <section class="card comparison-notes">${head('Ba cách gán cùng một khách','Các tham số được học từ cùng 308 khách. Tập xác thực gồm 66 khách chưa tham gia huấn luyện.')}
          <div class="methods">
          <div><h3>K-Means</h3><p>Gán cho tâm gần nhất trong sáu chiều theo khoảng cách Euclid. Mỗi lượt chạy thử 20 cách khởi tạo và giữ nghiệm có Inertia thấp nhất.</p></div>
          <div><h3>Ward</h3><p>Gộp hai nhánh làm tăng tổng bình phương sai lệch ít nhất. Cây chỉ học từ Train. Với khách mới, dự án dùng quy tắc bổ sung là chọn tâm trung bình của nhánh gần nhất.</p></div>
          <div><h3>Gaussian Mixture (GMM)</h3><p>Ước lượng hai phân phối Gaussian có ma trận hiệp phương sai đầy đủ. Để so sánh, mỗi khách được gán cho thành phần có xác suất hậu nghiệm cao hơn.</p></div>
          </div><p class="sub">Các chỉ số hình học có xu hướng ưu tiên cụm gọn. Chúng không đo hiệu quả kinh doanh. Thí nghiệm này bổ sung sau khi chốt mô hình, không dùng lại tập kiểm thử.</p>
          <a href="#danh-gia" class="more">Xem thí nghiệm chọn K và kết quả kiểm thử ${icon('arrow',16)}</a></section></div>`;
        $$('[data-anchor]').forEach(a=>a.onclick=e=>{e.preventDefault();$('#'+a.dataset.anchor).scrollIntoView({block:'start'})});
        $$('[data-split]').forEach(b=>b.onclick=()=>{
            comparePart=b.dataset.split;
            $$('[data-split]').forEach(x=>x.setAttribute('aria-pressed',x===b));
            updateComparison(c);
        });
        $('#zoom-ward').onclick=()=>openBox('Cây Ward · 308 khách','<div class="ward-frame">'+wardChart(c)+ '</div>'+wardLegend(c),true);
        $$('.corr-value').forEach(b=>b.onclick=()=>showCorrelation(c,b));
        showCorrelation(c,$('[data-corr="2-4"]'));
        updateComparison(c);
    }catch(e){
        if(ticket!==requestId)return;
        main.innerHTML='<section class="card loading"><h2>Chưa tải được đối chứng</h2><p id="err-bench"></p>'+btn('Thử lại','id="reload-bench"','reset','secondary')+'</section>';
        $('#err-bench').textContent=e.message;$('#reload-bench').onclick=comparisonPage;
    }
}
function updateComparison(c){
    const split=comparePart,ms=c.methods,points=c.points[split],n=points.length;
    const stats=ms.map(m=>m[split]),nom=compNames[split].toLowerCase();
    const diff=points.map((_,j)=>stats.some(s=>s.labels[j]!==stats[0].labels[j]));
    const indices=diff.flatMap((d,i)=>d?[i]:[]),count=indices.length;
    const best=k=>Math[k==='db'?'min':'max'](...stats.map(s=>s[k]));
    const display=(s,k)=>s[k]===best(k)?`<strong class="best">${fmt(s[k],4)}</strong>`:fmt(s[k],4);
    const compactScores=()=>table(['Chỉ số',...ms.map(m=>m.name)],[
        ['Silhouette ↑',...stats.map(s=>display(s,'sil'))],
        ['Davies–Bouldin ↓',...stats.map(s=>display(s,'db'))],
        ['Calinski–Harabasz ↑',...stats.map(s=>display(s,'ch'))],
        ['Cụm 0', ...stats.map(s=>s.sizes[0])],
        ['Cụm 1', ...stats.map(s=>s.sizes[1])],
        ['Lớn / nhỏ',...stats.map(s=>fmt(s.ratio,2)+'×')]
    ]);
    const same=stats.every(s=>s.sizes[0]===stats[0].sizes[0]);
    const intro=same?`Cả ba phương pháp đều chia thành hai nhóm ${stats[0].sizes.join(' và ')} khách. Danh sách khách trong từng nhóm vẫn khác nhau.`:
       `Nhóm nhỏ hơn của K-Means có ${Math.min(...stats[0].sizes)} khách, chiếm ${pct(stats[0].minority)}. Nhóm nhỏ hơn của GMM chiếm ${pct(stats[2].minority)}.`;
    $('#comparison-panel').innerHTML=`<section class="card" id="scores">
       ${head('Chất lượng phân cụm','Tập '+nom+' · '+n+' khách · K = 2 · Seed 42 cho K-Means và GMM',btn('Tải bảng CSV','id="scores-csv"','download','secondary'))}
       ${innerWidth<620?compactScores():table(['Thuật toán','Silhouette ↑','Davies–Bouldin ↓','Calinski–Harabasz ↑','Quy mô hai cụm','Lớn / nhỏ'],ms.map((m,i)=>{
          const s=stats[i];
          return [m.name,display(s,'sil'),display(s,'db'),display(s,'ch'),
             `<div class="pair-size" aria-label="Cụm 0 có ${s.sizes[0]}, cụm 1 có ${s.sizes[1]} khách"><b>${s.sizes[0]}</b><span class="stack">${s.sizes.map((v,i)=>`<i style="width:${100*v/n}%;background:${colors[i]}"></i>`).join('')}</span><b>${s.sizes[1]}</b></div>`,fmt(s.ratio,2)+'×'];
       }))}
       <div class="keys"><div>${legend(['Cụm 0','Cụm 1'])}</div><span class="sub">↑ cao hơn tốt hơn &nbsp; · &nbsp; ↓ thấp hơn tốt hơn &nbsp; · &nbsp; <b class="best">Tốt nhất trong cột</b></span></div>
       <details class="study-help"><summary>Vì sao dùng ba chỉ số này?</summary>
         <p><b>Silhouette</b> so sánh mức gần các điểm cùng cụm với mức gần cụm khác, nằm từ −1 đến 1. <b>Davies–Bouldin</b> đo độ phân tán so với khoảng cách giữa các tâm. <b>Calinski–Harabasz</b> so sánh độ phân tán giữa các cụm với trong cụm, có xét số mẫu và số cụm.</p>
         <p>Chỉ so các phương pháp trên cùng một tập. Không so trực tiếp Calinski–Harabasz của hai tập có kích thước khác nhau. Cột lớn / nhỏ là số khách nhóm lớn chia số khách nhóm nhỏ. Không ép các cụm thành 50/50 vì quy mô mua hàng có thể khác nhau tự nhiên. Dữ liệu không có nhãn phân khúc đúng để tính F1 phân loại hay tạo mẫu theo lớp bằng SMOTE. Channel và Region chỉ dùng để mô tả.</p>
       </details>
       </section>
       <section class="card" id="assignments">
       <div class="compare-intro"><div><div class="kicker">Tập ${nom}</div><h2>${count}/${n} khách có kết quả khác nhau</h2>
       <p>${intro}</p></div><label class="highlight-choice"><input id="highlight" type="checkbox" ${differingOnly?'checked':''}> Tô nổi ${count} khách</label></div>
       <div class="multi-map">${ms.map((m,i)=>`<div><h3>${m.name}</h3>${comparisonMap(points,stats[i],m.name,diff)}
         <p class="sub">${i?stats[i].changed+' khách khác K-Means':'Mốc đối chiếu'}</p></div>`).join('')}</div>
       <div class="mapkey">${legend(['Cụm 0','Cụm 1'])}<span><i class="diff-ring"></i>Có ít nhất một kết quả khác</span></div>
       <p class="sub">PCA giữ ${pct(sum(c.variance),2)} phương sai. Các biểu đồ dùng chung hai trục và vị trí khách. Mã 0/1 được ghép màu theo mức trùng với K-Means trên Train. Sự khác biệt giữa các thuật toán chưa chứng minh khách nào bị gán sai.</p>
       <details class="study-help" id="diff-list"><summary>Xem danh sách ${count} khách và cụm tương ứng</summary>
       ${table(['Mã khách','K-Means','Ward','GMM'],indices.map(j=>['#'+points[j][0],...stats.map(s=>chip(s.labels[j]))]))}</details>
       </section>`;
    const highlight=()=>$('.multi-map').classList.toggle('isolated',differingOnly);
    $('#highlight').onchange=e=>{differingOnly=e.target.checked;highlight()};
    highlight();
    $('#scores-csv').onclick=()=>{
        const data=[['Thuật toán','Tập','K','Silhouette','Davies-Bouldin','Calinski-Harabasz','Cụm 0','Cụm 1','Tỷ lệ nhóm nhỏ','Lớn / nhỏ'],...ms.map((m,i)=>{
            const s=stats[i];return [m.name,split,2,s.sil,s.db,s.ch,...s.sizes,s.minority,s.ratio];
        })];
        const url=URL.createObjectURL(new Blob(['\ufeff'+data.map(a=>a.join(',')).join('\r\n')],{type:'text/csv;charset=utf-8'}));
        const link=document.createElement('a');link.href=url;link.download='Doi_chung_'+split+'.csv';link.click();setTimeout(()=>URL.revokeObjectURL(url),1600);
    };
}
function comparisonMap(points,s,name,diff){
    const xmin=Math.floor(Math.min(...points.map(a=>a[1]))-.2),xmax=Math.ceil(Math.max(...points.map(a=>a[1]))+.2);
    const ymin=Math.floor(Math.min(...points.map(a=>a[2]))-.2),ymax=Math.ceil(Math.max(...points.map(a=>a[2]))+.2);
    const scale=Math.min(290/(xmax-xmin),189/(ymax-ymin));
    const x=a=>191+(a-(xmin+xmax)/2)*scale,y=b=>108-(b-(ymin+ymax)/2)*scale;
    let plot='';
    for(let j=-4;j<=4;j+=2){
        if(j>=xmin&&j<=xmax)plot+=`<path class="gridline" d="M${x(j)} 9V207"/><text x="${x(j)}" y="223">${j}</text>`;
        if(j>=ymin&&j<=ymax)plot+=`<path class="gridline" d="M37 ${y(j)}H345"/><text x="20" y="${y(j)+4}">${j}</text>`;
    }
    plot+='<text x="191" y="242">PC1</text><text transform="translate(10 108) rotate(-90)">PC2</text>';
    const order=points.map((_,i)=>i).sort((a,b)=>Number(diff[a])-Number(diff[b]));
    plot+=order.map(j=>{
        const [id,a,b]=points[j],i=s.labels[j],r=points.length>100?3.2:4.4;
        return `<g class="${diff[j]?'discord':'agree'}" transform="translate(${x(a)} ${y(b)})" data-tip="Khách #${id} · ${name} · Cụm ${i}">${diff[j]?`<circle r="${r+2}" stroke="#173935" fill="none" stroke-width="1.2"/>`:''}<circle r="${r}" fill="${colors[i]}" stroke="#fffdf5" stroke-width=".65"/></g>`;
    }).join('');
    return axes(356,248,name+' trên bản đồ PCA',plot);
}
function stabilitySection(c){
    const cells=v=>v?[fmt(v.mean,4),fmt(v.low,4)+' – '+fmt(v.high,4)]:['Không áp dụng','—'];
    const km=c.methods[0],ref=km.stability;
    return `<section class="card" id="robustness">
        ${head('Kết quả có ổn định khi đổi dữ liệu?','Đánh giá riêng trên cùng 66 khách xác thực · 10 lần chạy tạo 45 cặp cho mỗi phép thử')}
        ${table(['Phương pháp','ARI đổi seed','Min – Max (seed)','ARI đổi mẫu','Min – Max (mẫu)'],c.methods.map(m=>[m.name,...cells(m.stability.init),...cells(m.stability.subsample)]))}
        <div class="methods"><div><h3>Đổi khởi tạo</h3><p>Cố định 308 khách, đổi seed từ 0 đến 9. Ward không dùng khởi tạo ngẫu nhiên. ARI = 1 khi các phân hoạch trùng khớp, kể cả đảo mã cụm.</p></div>
        <div><h3>Đổi mẫu huấn luyện</h3><p>Mỗi lượt lấy ${c.sub_n}/308 khách không hoàn lại, học lại bộ chuẩn hóa và cả ba mô hình trên cùng mẫu. Cố định seed mô hình ở 42.</p></div>
        <div><h3>Đọc kết quả</h3><p>ARI trung bình của K-Means từ ${fmt(ref.init.mean,4)} khi đổi seed xuống ${fmt(ref.subsample.mean,4)} khi đổi mẫu. Độ ổn định còn phụ thuộc vào khách được chọn.</p></div></div>
        ${notice(`Silhouette của K-Means từ <b>${fmt(km.train.sil,4)}</b> trên Train xuống <b>${fmt(km.validation.sil,4)}</b> trên Validation. Chênh lệch ${fmt(km.train.sil-km.validation.sil,4)} chỉ là một dấu hiệu để xem xét khả năng khái quát. Một lần chia tập chưa đủ để loại trừ nguy cơ quá khớp.`)}
        </section>`;
}

function wardChart(c){
    const tree=c.ward,W=810,H=308,x=a=>58+6*a,y=b=>260-232*b/tree.last;
    let lines='<text x="30" y="14">Độ cao</text>';
    for(let j=0;j<=tree.last;j+=5)lines+=`<path class="gridline" d="M55 ${y(j)}H785"/><text x="29" y="${y(j)+4}">${j}</text>`;
    const col=t=>colors[tree.leaves[Math.min(11,Math.floor(t/10))].label];
    tree.x.forEach((xx,j)=>{
        const yy=tree.y[j], top=yy[1],last=top>tree.cut;
        if(last)[0,3].forEach(i=>{lines+=`<path d="M${x(xx[i])} ${y(yy[i])}V${y(tree.cut)}" stroke="${col(xx[i])}" stroke-width="3" fill="none"/>`});
        lines+=`<path data-tip="Độ cao gộp · ${fmt(top,3)}" d="M${x(xx[0])} ${y(last?tree.cut:yy[0])}V${y(top)}H${x(xx[3])}V${y(last?tree.cut:yy[3])}" stroke="${last?'#103b38':col(xx[0])}" stroke-width="3" fill="none"/>`;
    });
    lines+=`<path stroke="#153f36" stroke-width="1.4" stroke-dasharray="6 5" d="M55 ${y(tree.cut)}H785"/><text x="121" y="${y(tree.cut)-8}">Cắt tại ${fmt(tree.cut,2)}</text>`;
    lines+=tree.leaves.map((leaf,i)=>`<text x="${x(10*i+5)}" y="279" style="font-weight:700;fill:${leaf.label?'#ac4515':'#066760'}">${leaf.n}</text>`).join('');
    return axes(W,H,'Cây phân cụm Ward với 12 nhánh rút gọn',lines+'<text x="414" y="302">Số khách trong nhánh con</text>');
}
function wardLegend(c){
    return legend(c.methods[1].train.sizes.map((n,i)=>'Cụm '+i+' · '+n+' khách'));
}
function correlationSection(c){
    const x=['Đồ tươi','Sữa','Tạp hóa','Đông lạnh','Tẩy rửa','Đặc sản'];
    const header='<span></span>'+x.map(g=>`<span>${g}</span>`).join('');
    const matrix=c.corr.map((row,i)=>`<span class="side-label">${x[i]}</span>`+row.map((r,j)=>{
        const tone=r>=0?'9,105,94':'180,71,23';
        return `<button class="corr-value" data-corr="${i}-${j}" aria-pressed="false" aria-label="${groups[i]} và ${groups[j]}, r = ${fmt(r,3)}" style="background-color:rgba(${tone},${.03+.95*Math.abs(r)});color:${Math.abs(r)>.63?'#fff':'#143d38'}">${fmt(Math.abs(r)<.005?0:r,2)}</button>`;
    }).join('')).join('');
    return `<section class="card" id="matrix">
        ${head('Các khoản chi trong năm liên hệ thế nào?','Tương quan Pearson giữa các mức chi năm trên dữ liệu gốc của 308 khách huấn luyện. Chọn một ô để xem chi tiết.')}
        <div class="corr-view"><div><div class="corr-grid">${header}${matrix}</div>
        <div class="gradient-key"><span>−1</span><i></i><span>+1</span></div></div>
        <div class="read-corr"><div class="kicker">Hệ số Pearson</div><div id="corr-desc" aria-live="polite"></div>
        <p class="sub">“Tẩy rửa” bao gồm cả sản phẩm giấy. Hai khoản chi tương quan mạnh có thể cùng nhấn mạnh một kiểu mua hàng. Dự án vẫn giữ đủ sáu biến theo đề.</p>
        <p class="sub">Dữ liệu tổng hợp theo năm, không cho biết hai món có nằm trên cùng hóa đơn hay có quan hệ nhân quả.</p></div></div></section>`;
}
function showCorrelation(c,b){
    const [i,j]=b.dataset.corr.split('-').map(Number),r=c.corr[i][j];
    $$('.corr-value').forEach(v=>v.setAttribute('aria-pressed',v===b));
    const explanation=i===j?'Một biến luôn tương quan hoàn toàn với chính nó khi có phương sai dương.':
        Math.abs(r)<.1?'Hai mức chi hầu như không có liên hệ tuyến tính trong mẫu này. Vẫn có thể tồn tại liên hệ phi tuyến.':
        r>0?'Trong mẫu này, khách chi nhiều cho khoản thứ nhất có xu hướng chi nhiều hơn cho khoản thứ hai.':'Trong mẫu này, hai mức chi có xu hướng biến động ngược chiều.';
    $('#corr-desc').innerHTML=`<h3>${groups[i]} × ${groups[j]}</h3><strong>r = ${fmt(r,4)}</strong><p>${explanation}</p>`;
}
