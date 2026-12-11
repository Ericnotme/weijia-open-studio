(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const put = (id, value) => { $(id).textContent = value; };
  const number = v => v.toLocaleString('zh-CN', {maximumFractionDigits: 2});
  const cash = v => (v < 0 ? '−' : '') + '¥' + number(Math.abs(v));
  const pct = v => (v < 0 ? '−' : v > 0 ? '+' : '') + (Math.abs(v) * 100).toFixed(1) + '%';
  const day = d => d.toISOString().slice(0, 10);
  const dayMs = 86400000;
  const teal = '#006b60', rust = '#b63c17', ink = '#172f30';

  function chart(id, {label, data, extra, ticks, format, draw}) {
    const width = Math.max(230, $(id).clientWidth);
    const height = id === 'cashGraph' ? 170 : width > 540 ? 300 : 230;
    const last = data[data.length - 1][0];
    const text = (x, y, s, anchor = 'end') =>
      `<text x="${x}" y="${y}" text-anchor="${anchor}" font-size="11" fill="#526765">${s}</text>`;
    const line = (x1, y1, x2, y2, stroke, attr = '') =>
      `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${stroke}" ${attr}/>`;
    const values = data.map(p => p[1]).concat(extra, 0);
    const min = Math.min(...values), max = Math.max(...values);
    const range = (max - min || 1) / 4;
    const base = Math.pow(10, Math.floor(Math.log10(range)));
    const step = base * [1, 2, 2.5, 5, 10].find(k => k * base >= range);
    const hi = Math.max(0, Math.ceil(max / step)) || (min === 0 ? 1 : 0);
    const lo = Math.floor(min / step);
    const marks = Array.from({length: hi - lo + 1}, (_, i) => (i + lo) * step);
    const left = Math.max(36, ...marks.map(v => format(v).length * 6.8 + 14));
    const x = d => left + (width - left - 10) * d / last;
    const y = v => 14 + (height - 45) * (hi - v / step) / (hi - lo);
    const dot = (d, value, color, fill = color) =>
      `<circle cx="${x(d)}" cy="${y(value)}" r="4" stroke="${color}" fill="${fill}" stroke-width="2"/>`;
    let graph = `<svg viewBox="0 0 ${width} ${height}" role="img" aria-label="${label}">`;
    for (const m of marks) {
      graph += line(left, y(m), x(last), y(m), m === 0 ? '#879c91' : '#d3dbd1');
      graph += text(left - 9, y(m) + 4, format(m));
    }
    ticks.forEach(([d, label]) => {
      graph += text(x(d), height - 6, label, d === 0 ? 'start' : d === last ? 'end' : 'middle');
    });
    const coords = data.map(([d, v]) => x(d) + ',' + y(v)).join(' ');
    graph += `<polyline points="${coords}" stroke="${teal}" stroke-width="2.4" fill="none" stroke-linejoin="round"/>`;
    graph += draw({x, y, dot, line});
    $(id).innerHTML = graph + '</svg>';
  }

  function stress() {
    const fields = ['total','lock','burn','shock'].map($);
    const [total, lock, burn, shock] = fields.map(field => field.valueAsNumber);
    const drop = +$('drop').value;
    put('pct', drop + '%');
    const msg = fields.some(f => !f.validity.valid) ? '各项金额请输入 0 至 10 亿之间的整数。' :
      lock > total ? '锁定金额超过可支配现金，请调整示例。' : '';
    $('notice').hidden = !msg;
    $('cashResult').hidden = !!msg;
    put('notice', msg);
    $('peerRisk').hidden = !!msg || !$('buddy').checked;
    if (msg) return;
    const start = total - lock;
    const free = n => start - burn * n - (n >= 12 ? shock : 0);
    const end = free(36);
    const shortage = Array.from({length:36}, (_, i) => i + 1).find(n => free(n) < 0);
    const runway = $('buddy').checked ? 39 : 36;
    const margin = total - burn * runway - shock;
    put('limit', margin >= 0 ?
      `只考虑这 ${runway} 个月，现金刚好不为负的锁定上限为 ${cash(margin)}，尚未留缓冲。` :
      `即使不锁，${runway} 个月内现金仍差 ${cash(-margin)}。`);
    put('peerRisk', `如果同伴失联，多等 90 天按 3 个月估算。这段时间还需 ${cash(3*burn)}，第 39 个月的现金余额为 ${cash(free(39))}。实际等待还受出块时间影响。`);
    put('net', cash(end));
    $('net').classList.toggle('negative', end < 0);
    put('residual', cash(lock * (100 - drop) / 100));
    put('verdict', shortage ? `第 ${shortage} 个月开始缺钱，三年内还差 ${cash(-end)}。` :
      end === 0 ? '现金刚好用完，没有额外缓冲。' : '按这组假设，现金足够覆盖 36 个月的支出。');
    chart('cashGraph', {
      label:'锁外现金随时间的变化，单位元',
      data:[[0,start],[12,start-12*burn],[12,free(12)],[36,end]], extra:[],
      ticks:[[0,'建单'],[12,'12 月'],[24,'24 月'],[36,'36 月']],
      format:v => (v < 0 ? '−' : '') + (Math.abs(v) >= 10000 ?
        +(Math.abs(v)/10000).toPrecision(4) + '万' : +Math.abs(v).toFixed(3)),
      draw:({dot, x, y, line}) => line(x(12),y(start-12*burn),x(12),y(free(12)),rust,'stroke-width="2.5"') +
        (shock ? dot(12,free(12),rust) : '') + dot(36,end,end < 0 ? rust : teal)
    });
  }

  function policy() {
    const joint = $('buddy').checked;
    const now = new Date(), mature = new Date(now);
    mature.setUTCFullYear(now.getUTCFullYear() + 3);
    const events = [[now, '建单起锁定'], [mature, joint ? '到期后由 A 与 B 共签' : '到期后 A 可单签']];
    if (joint) events.push([new Date(+mature + 90 * dayMs), 'A 可单签']);
    $('timeline').innerHTML = events.map(([date, text]) => `<li><b>${day(date)}</b>${text}</li>`).join('');
    put('rule', joint ? 'A 是持有人，B 是同伴。到期后前 90 天需两人共签，之后 A 可独立操作。B 永远无法代替 A。' :
      'A 是持有人。到期前无法花费，丢失签名密钥也不会因到期而恢复。');
  }

  const episodes = window.HOLD_HISTORY;
  function replay() {
    if (!episodes?.length) {
      put('history', '未加载本地历史数据，请检查 research/research.js。');
      return;
    }
    const row = episodes[$('episode').selectedIndex];
    const sold = row.exit !== null;
    const dateAt = n => day(new Date(Date.parse(row.date + 'T00:00:00Z') + n * dayMs));
    put('entry', `买入价 $${number(row.price)}　·　期末 ${dateAt(1095)}`);
    put('end', pct(row.end));
    put('sell', pct(sold ? row.exit : row.end));
    $('sell').classList.toggle('held', !sold);
    put('worst', pct(row.worst));
    $('lineExit').hidden = !sold;
    const action = sold ? `第 ${row.exitDay} 天开盘模拟卖出，收益为 ${pct(row.exit)}。` :
      '这轮未触发止损，两种策略结果相同。';
    put('example', `${action}持有期间，第 ${row.worstDay} 天盘中价格较买价下跌 ${pct(-row.worst).slice(1)}。`);
    chart('historyGraph', {
      label:'持有收益率与模拟止损路径',
      data:row.path, extra:[row.worst,row.exit ?? 0],
      ticks:[[0,'买入'],[365,'365 天'],[730,'730 天'],[1095,'1,095 天']],
      format:v => +(v*100).toFixed(2) + '%',
      draw:({dot, x, y, line}) => (sold ?
        line(x(row.exitDay),y(row.exit),x(1095),y(row.exit),rust,'stroke-dasharray="6 4" stroke-width="2"') +
        dot(row.exitDay,row.exit,rust) : '') + dot(1095,row.end,teal) + dot(row.worstDay,row.worst,ink,'#f9f8f1')
    });
  }

  episodes?.forEach((row, i) => $('episode').add(new Option(row.date, row.date, false, i === 4)));
  $('scenario').addEventListener('input', stress);
  $('scenario').addEventListener('reset', () => setTimeout(() => { $('buddy').checked = false; policy(); stress(); }, 0));
  $('scenario').addEventListener('submit', e => e.preventDefault());
  $('buddy').addEventListener('change', () => { policy(); stress(); });
  $('episode').addEventListener('change', replay);
  window.addEventListener('resize', () => {stress(); replay();});
  stress();
  policy();
  replay();
})();
