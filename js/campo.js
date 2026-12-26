/* Campo entre as cidades (T-070): veste com peças o que o bloco "campo" de js/genese.js sorteou.
   De lá vêm nomes ("sede", "sebeViva", "trigo"); aqui cada cenário diz que peça responde por eles. As peças próprias estão em pecas/<cenario>_campo.js.
   Uma linha: famílias possíveis com peso e, se preciso, o tamanho que a peça deve ter em quadrados (c: comprimento, a escala sai daí). */
M.parte(function (M) {
  'use strict';
  const C = M.CAMPO = {
    dnd: {
      sede: { casa: 3, cabana: 2 }, moradia: { cabana: 4, casa: 3, casebre: 1.5 }, celeiro: { celeiroPalha: 1, estabulo: .01 }, capela: { capela: 1 }, estalagem: { estalagem: 1, taverna: 1 }, moinho: { moinho: 1 }, poco: { poco: 1 }, meda: { meda: 1, feno: .01 }, carga: { carroFeno: 1.5, carroca: 1 }, canteiro: { horta: 1 },
      arvoreSitio: { carvalho: 3, macieira: 1 }, arvoreSebe: { carvalho: 1 }, sebeViva: { sebeViva: 1, sebe: .01 }, muroPedra: { muroPedra: 1 }, cercaCampo: { cercaCampo: 1, cerca: .01 }, fruteira: { macieira: 1 }, vinha: { vinha: 1 }, trigo: { trigo: 1 }, trigoP: { trigoP: 1 }, cevada: { cevada: 1 }, cevadaP: { cevadaP: 1 }, linho: { linho: 1 }, linhoP: { linhoP: 1 }, repolho: { repolho: 1 }, repolhoP: { repolhoP: 1 }, restolho: { restolho: 1 }, restolhoP: { restolhoP: 1 }, abobora: { abobora: 1 }, aboboraP: { aboboraP: 1 }, feixe: { feixe: 1 }, espantalho: { espantalho: 1 },
      florCampo: { flores: 1 }, ovelha: { ovelha: 1 }, vaca: { vaca: 1 }, galinha: { galinha: 1 }, cocho: { cocho: 1 }, colmeia: { colmeia: 1 }, lenha: { lenha: 1, tronco: .01 }, barril: { barril: 1 }, saco: { saco: 1 }, lapide: { lapide: 1 }, oratorio: { oratorio: 1 }, legua: { legua: 1 }, placa: { placa: 1 }
    },
    cthulhu: {
      sede: { casebre: 2, casarao: 1 }, moradia: { casebre: 3, casarao: 1 }, celeiro: { celeiroVelho: 1, galpao: .01 }, capela: { igreja: 1 }, moinhoMorto: { moinhoMorto: 1 }, poco: { poco: 1 }, canteiro: { horta: 1, abobora: .01 }, carga: { carro: 1 }, estalagem: { casarao: 1 }, arvoreSitio: { arvore_torta: 2, arvore_seca: 1 }, arvoreSebe: { arvore_torta: 2, arvore_seca: 1 }, arvoreMorta: { arvore_seca: 1 }, fruteira: { arvore_torta: 1 },
      milho: { milho: 1 }, milhoP: { milhoP: 1 }, ovelha: { vaca: 1 }, florCampo: { pedrinhas: 1 }, colmeia: {}, lapide: { lapide: 1 }, sebeViva: { sebeViva: 1, arbusto: .01 }, cercaCampo: { cercaCampo: 1, cerca: .01 }
    },
    cyberpunk: {
      sede: { barraco: 1 }, moradia: { barraco: 3, conteiner: 1 }, celeiro: { galpaoAgro: 1, conteiner: .01 }, capela: { barraco: 1 }, poco: { tanque: 1 }, meda: { pneus: 1, sucata: 1 }, carga: { van: 1 }, canteiro: { calhaP: 1 }, arvoreSitio: { arvore_seca: 1, palmeira: 1 }, arvoreSebe: { arvore_seca: 1 }, galinha: {}, colmeia: {}, espantalho: { drone: 1 }, lenha: { sucata: 1 }, barril: { tanque: 1 }, florCampo: { sucata: 1 }, legua: { poste: 1 }, placa: { letreiro: 1 },
      estufa: { estufa: 1 }, painel: { painel: 1 }, painelP: { painelP: 1 }, calha: { calha: 1 }, calhaP: { calhaP: 1 }, soja: { soja: 1 }, sojaP: { sojaP: 1 }, cercaCampo: { cercaCampo: 1, barreira: .01 }, sucata: { sucata: 1 }, pneus: { pneus: 1 }, conteiner: { conteiner: 1 }, barraco: { barraco: 1 }, antena: { antena: 1 }, posto: { barraco: 1 }, loja: { barraco: 1 }, veiculo: { carro: 1 }
    },
    moderno: {
      sede: { casa: 1 }, moradia: { casa: 1 }, celeiro: { celeiro: 1 }, capela: { capelaRoca: 1 }, posto: { posto: 1 }, loja: { loja: 1 }, veiculo: { carro: 1 }, poco: { silo: 1 }, meda: { feno: 1 }, carga: { trator: 2, caminhonete: 1 }, canteiro: { repolhoP: 1 }, arvoreSitio: { arvore: 1 }, arvoreSebe: { arvore: 1 }, fruteira: { macieira: 1, arvore: .01 }, florCampo: { flores: 1 }, feixe: { feno: 1 }, placa: { poste: 1 }, colmeia: {}, lenha: { feno: 1 }, barril: {}, outdoor: { outdoor: 1 },
      estufa: { estufa: 1 }, painel: { painel: 1 }, painelP: { painelP: 1 }, soja: { soja: 1 }, sojaP: { sojaP: 1 }, milho: { milho: 1 }, milhoP: { milhoP: 1 }, cafe: { cafe: 1 }, sebeViva: { sebeViva: 1, cerca_viva: .01 }, cercaCampo: { cercaCampo: 1, cerca: .01 }
    }
  };
  // a primeira família com peça na folha e peso de verdade; peso .01 é a peça comum que entra enquanto a própria não vem
  // cenários que já têm folha própria do campo; os outros usam o que houver na folha comum
  C.folhas = ['dnd', 'cthulhu', 'cyberpunk', 'moderno'];
  M.campoPecas = function (m, l, pac) {
    const T = C[m.cenario] || C.dnd, D = C.dnd, so = m.cenario === 'dnd' ? null : D;
    for (const [n, x, y, g, e, f, v] of l) {
      const q0 = T[n] || (so && so[n]); if (!q0) continue; let s = 0; for (const k in q0) if (pac.fam[k]) s += q0[k]; if (!s) continue; let h = v * s, q = null; for (const k in q0) { if (!pac.fam[k]) continue; q = pac.fam[k]; if ((h -= q0[k]) < 0) break; }
      const p = q[Math.floor(v * 7919 % 1 * q.length)]; m.pecas.push({ p: p.id, x, y, g, e, f: !!f });
    }
  };
});
