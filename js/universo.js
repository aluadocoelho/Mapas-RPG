/* O universo de um mundo: o documento de cada plano que a pessoa visitou, juntos no mesmo arquivo e na mesma guarda do navegador.
   O plano aberto continua sendo o documento principal; os outros vão em `outros`. Um mundo que nunca saiu do plano de origem é salvo como sempre foi. */
(function (M) {
  'use strict';
  const id = d => d.plano || 'base', cabeca = M.cabecaMundo, de = M.mundoDe, emp = M.empacotaMundo, des = M.desempacotaMundo, porLer = new Set();
  M.universoDe = d => d.universo || (d.universo = { docs: { [id(d)]: d }, perdidos: [] });
  const outros = d => d.universo ? Object.values(d.universo.docs).filter(o => o !== d) : [];
  M.docsDe = d => [d, ...outros(d)];
  // o documento daquele plano: o que a pessoa já tem ou um novo. Só entra no universo quando ela chega lá
  M.docDoPlano = (d, para) => {
    const u = M.universoDe(d); if (u.docs[para]) return u.docs[para]; const p = M.planoDe(d.cenario, para), irmao = M.planoIrmao(p), raiz = u.docs.base || Object.values(u.docs).find(o => M.planoIrmao(M.planoDe(o.cenario, o.plano))); const n = M.novoMundo({ cenario: d.cenario, semente: d.semente, nome: d.nome, plano: p ? p.id : '' });
    if (irmao && raiz) { if (raiz.planeta) n.planeta = raiz.planeta; n.ger = raiz.ger; n.mega = raiz.mega; n.antigas = (raiz.antigas || []).slice(); if (!p) n.luz = { ...raiz.luz }; } n.universo = u; return n;
  };
  M.entraNoUniverso = d => { M.universoDe(d).docs[id(d)] = d; };

  // ---------- guardar e abrir
  M.cabecaMundo = d => { const c = cabeca(d), l = outros(d); if (d.planoPerdido) c.plano = d.planoPerdido; if (l.length || d.universo && d.universo.perdidos.length) c.outros = [...l.map(cabeca), ...d.universo.perdidos]; return c; };
  const poe = (d, o) => { const u = M.universoDe(d), k = id(o); if (u.docs[k]) return false; o.universo = u; u.docs[k] = o; return true; };
  const conhece = (d, o) => o && typeof o === 'object' && o.cenario === d.cenario && (!o.plano || !!M.planoDe(d.cenario, o.plano) || o.plano === 'base');
  M.mundoDe = (j, qs) => {
    const d = de(j, qs), l = Array.isArray(j.outros) ? j.outros.slice(0, 40) : []; for (const o of l) { if (!conhece(d, o)) { if (o && typeof o === 'object') M.universoDe(d).perdidos.push(o); continue; } const n = de({ ...o, formato: 'mundo-rpg', semente: d.semente }, []); if (poe(d, n) && o.id) { n.porLer = true; porLer.add(n); } } return d;
  };
  // as quadras de um plano ficam no disco até alguém ir para lá
  M.acordaPlano = async d => { if (!d.porLer) return d; const qs = await M.guarda.pegaQuadras(d.id), t = de(cabeca(d), qs); for (const [k, q] of t.quadras) if (!d.quadras.has(k)) d.quadras.set(k, q); if (t.cenas && !d.cenas) d.cenas = t.cenas; d.porLer = false; porLer.delete(d); return d; };
  M.empacotaMundo = async d => { const r = await emp(d), l = outros(d); if (l.length || r.outros) { r.outros = d.universo ? [...d.universo.perdidos] : []; for (const o of l) { await M.acordaPlano(o); const q = await emp(o); delete q.outros; r.outros.push(q); } if (!r.outros.length) delete r.outros; } return r; };
  M.desempacotaMundo = async j => { const l = Array.isArray(j && j.outros) ? j.outros.slice(0, 40) : [], d = await des({ ...j, outros: undefined }); for (const o of l) { if (!conhece(d, o)) { if (o && typeof o === 'object') M.universoDe(d).perdidos.push(o); continue; } poe(d, await des({ ...o, formato: 'mundo-rpg', semente: d.semente, outros: undefined })); } return d; };
  // o que mudou nos planos que não estão abertos
  M.guardaPlanos = async d => { for (const o of outros(d)) { const l = [...o.quadras.values()].filter(q => q.sujo); if (!l.length) continue; l.forEach(q => { q.sujo = false; }); try { await M.guarda.poeQuadras(o.id, await Promise.all(l.map(M.quadraDisco))); } catch (e) { l.forEach(q => { q.sujo = true; }); throw e; } } };
  // apaga do navegador as quadras de outros universos. O que ainda pode voltar pelo desfazer é lido antes
  M.limpaQuadras = async d => { const meus = new Set(M.docsDe(d)); for (const o of [...porLer]) if (!meus.has(o)) { try { await M.acordaPlano(o); for (const q of o.quadras.values()) q.sujo = true; } catch (e) { porLer.delete(o); } } return M.guarda.soQuadras([...meus].map(o => o.id).concat(d.universo ? d.universo.perdidos.map(o => String(o.id || '')).filter(Boolean) : [])); };
})(window.M);
