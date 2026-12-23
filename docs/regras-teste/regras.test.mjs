import { test, before, beforeEach, after } from 'node:test';
import { readFileSync } from 'node:fs';
import assert from 'node:assert/strict';
import { initializeTestEnvironment, assertFails, assertSucceeds } from '@firebase/rules-unit-testing';
import { doc, setDoc, getDoc, updateDoc, deleteDoc, writeBatch, serverTimestamp, arrayUnion, arrayRemove, Timestamp, getDocs, collection } from 'firebase/firestore';

// Regras de docs/firestore.rules contra o emulador: node --test (ver README.md desta pasta).
const REGRAS = process.env.REGRAS ?? new URL('../firestore.rules', import.meta.url);
const CASA = 'casa_0123456789abcdef', CONVITE = 'ABCDE23456';
let env;
const db = (uid) => (uid ? env.authenticatedContext(uid) : env.unauthenticatedContext()).firestore();
const semRegras = (f) => env.withSecurityRulesDisabled((c) => f(c.firestore()));

before(async () => {
  env = await initializeTestEnvironment({
    projectId: 'demo-gastos',
    firestore: { rules: readFileSync(REGRAS, 'utf8'), host: '127.0.0.1', port: Number(process.env.PORTA ?? 8085) },
  });
});
after(() => env.cleanup());
beforeEach(async () => {
  await env.clearFirestore();
  await semRegras(async (d) => {
    await setDoc(doc(d, 'households', CASA), { members: ['ana'], createdAt: Timestamp.now() });
    await setDoc(doc(d, 'invites', CONVITE), {
      householdId: CASA, createdBy: 'ana', createdAt: Timestamp.now(), used: false,
      expiresAt: Timestamp.fromMillis(Date.now() + 3600e3),
    });
  });
});

const entrar = (uid, { casa = true, convite = true } = {}) => {
  const d = db(uid), b = writeBatch(d);
  if (casa) b.update(doc(d, 'households', CASA), { members: arrayUnion(uid), joinInvite: CONVITE });
  if (convite) b.update(doc(d, 'invites', CONVITE), { used: true, usedBy: uid });
  return b.commit();
};

test('criar casa: só para si e com a hora do servidor', async () => {
  const d = db('caio'), nova = doc(d, 'households', 'outra_0123456789abcdef');
  await assertFails(setDoc(nova, { members: ['caio'], createdAt: Timestamp.fromMillis(0) }));
  await assertFails(setDoc(nova, { members: ['caio', 'ana'], createdAt: serverTimestamp() }));
  await assertSucceeds(setDoc(nova, { members: ['caio'], createdAt: serverTimestamp() }));
});

test('convite: membro cria, estranho não', async () => {
  const dados = (uid) => ({
    householdId: CASA, createdBy: uid, createdAt: serverTimestamp(), used: false,
    expiresAt: Timestamp.fromMillis(Date.now() + 24 * 3600e3),
  });
  await assertSucceeds(setDoc(doc(db('ana'), 'invites', 'ZZZZZ23456'), dados('ana')));
  await assertFails(setDoc(doc(db('caio'), 'invites', 'YYYYY23456'), dados('caio')));
});

test('entrar: precisa gastar o convite na mesma transação', async () => {
  await assertFails(entrar('bia', { convite: false }));
  await assertFails(entrar('bia', { casa: false }));
  await assertSucceeds(entrar('bia'));
});

test('entrar: convite gasto, vencido ou casa cheia não passa', async () => {
  await assertSucceeds(entrar('bia'));
  await assertFails(entrar('caio'));
  await semRegras((d) => updateDoc(doc(d, 'invites', CONVITE), { used: false }));
  await assertFails(entrar('caio'));
  await semRegras(async (d) => {
    await updateDoc(doc(d, 'households', CASA), { members: ['ana'] });
    await updateDoc(doc(d, 'invites', CONVITE), { expiresAt: Timestamp.fromMillis(Date.now() - 1000) });
  });
  await assertFails(entrar('caio'));
});

// remover o OUTRO passou a valer (troca de celular): ver "trocar de celular" abaixo
test('sair: a si mesmo, e perde o acesso', async () => {
  await assertSucceeds(entrar('bia'));
  await assertSucceeds(updateDoc(doc(db('bia'), 'households', CASA), { members: arrayRemove('bia') }));
  await assertFails(getDoc(doc(db('bia'), 'households', CASA)));
});

test('quem não é da casa não lê nem escreve', async () => {
  for (const uid of ['caio', null]) {
    await assertFails(getDocs(collection(db(uid), 'households', CASA, 'transactions')));
    await assertFails(getDocs(collection(db(uid), 'households', CASA, 'treinador')));
    await assertFails(gravar('limite', {}, uid));
  }
});

const lancamento = (extra = {}) => ({
  id: 'x1', amountCents: 1500, type: 'EXPENSE', description: 'Padaria', category: 'Comida', person: 'Ana',
  bankName: null, source: 'MANUAL', status: 'CONFIRMED', occurredAtMillis: 1, createdAtMillis: 1, dedupKey: null,
  note: null, deleted: false, updatedAtMillis: 10, updatedAt: serverTimestamp(), ...extra,
});
test('lançamento: válido passa, inválido, velho e exclusão física não', async () => {
  const ref = doc(db('ana'), 'households', CASA, 'transactions', 'x1');
  await assertSucceeds(setDoc(ref, lancamento(), { merge: true }));
  await assertFails(setDoc(ref, lancamento({ updatedAtMillis: 9 }), { merge: true }));
  await assertFails(setDoc(ref, lancamento({ updatedAtMillis: 11, amountCents: '1500' }), { merge: true }));
  await assertSucceeds(setDoc(ref, lancamento({ updatedAtMillis: 12, deleted: true }), { merge: true }));
  await assertFails(deleteDoc(ref));
});

// exatamente os campos de TreinadorSync.toMap
const TIPOS = {
  divida: { nome: 'Cartão', saldoInicialCents: 1, saldoBaseCents: 1, saldoBaseEmMillis: 1, jurosCentesimosPctMes: 1299,
    parcelaMinCents: 0, diaVencimento: 10, criadaEmMillis: 1, quitadaEmMillis: null },
  meta: { nome: 'Reserva', tipoMeta: 'RESERVA', alvoCents: 1, aporteMensalCents: 0, prazoEpochDay: null, criadaEmMillis: 1, concluidaEmMillis: 5 },
  movimento: { alvoTipo: 'DIVIDA', alvoId: 'd1', valorCents: 100, quandoMillis: 1, pessoa: 'Ana', txId: null },
  limite: { categoria: 'Lazer/Bar', limiteCents: 5000 },
  conta: { nome: 'Luz', valorCents: 1, diaVencimento: 5, categoria: 'Casa', ativa: true, pagaMes: '2026-12|tx:3f2b8c1e-5d47-4a90-9e1b-7c6a0d8f2b35' },
  desejo: { nome: 'Fone', valorCents: 1, criadoEmMillis: 1, lembrarEmMillis: 2, estado: 'ESPERANDO', decididoEmMillis: null, pessoa: 'Ana' },
  config: { valor: 'AVALANCHE' },
};
function gravar(tipo, extra = {}, uid = 'ana', docId) {
  const id = tipo === 'limite' ? 'Lazer/Bar/X' : 'a1';
  const ref = doc(db(uid), 'households', CASA, 'treinador', docId ?? `${tipo}_${id}`.replaceAll('/', '_'));
  return setDoc(ref, { tipo, id, updatedAtMillis: 10, deleted: false, updatedAt: serverTimestamp(), ...TIPOS[tipo], ...extra }, { merge: true });
}
for (const tipo of Object.keys(TIPOS)) {
  test(`treinador/${tipo}: o que o app grava passa; lixo não`, async () => {
    await assertSucceeds(gravar(tipo));
    await assertSucceeds(gravar(tipo, { updatedAtMillis: 11, deleted: true }));
    await assertFails(gravar(tipo, { updatedAtMillis: 5 }));
    await assertFails(gravar(tipo, { updatedAtMillis: 12, intruso: 1 }));
    await assertFails(gravar(tipo, { updatedAtMillis: 12 }, 'ana', `${tipo}_outro`));
    for (const [campo, v] of Object.entries(TIPOS[tipo])) {
      const ruim = typeof v === 'string' ? 'x'.repeat(5000) : 'texto'.repeat(100);
      await assertFails(gravar(tipo, { updatedAtMillis: 12, [campo]: ruim }));
    }
  });
}
test('treinador: tipo desconhecido não passa', () => assertFails(gravar('config', { tipo: 'outro' }, 'ana', 'outro_a1')));

const casa = (uid) => doc(db(uid), 'households', CASA);

test('trocar de celular: um membro tira o outro e o novo entra', async () => {
  await assertSucceeds(entrar('bia'));
  await assertSucceeds(updateDoc(casa('ana'), { members: arrayRemove('bia') }));
  await assertFails(getDoc(casa('bia')));
  await assertFails(getDocs(collection(db('bia'), 'households', CASA, 'transactions')));
  await semRegras((d) => updateDoc(doc(d, 'invites', CONVITE), { used: false }));
  await assertSucceeds(entrar('bia2'));
});

test('remover: estranho não, nem a si e ao outro juntos, nem trocando um uid por outro', async () => {
  await assertSucceeds(entrar('bia'));
  await assertFails(updateDoc(casa('caio'), { members: arrayRemove('bia') }));
  await assertFails(updateDoc(casa('caio'), { members: ['caio'] }));
  await assertFails(updateDoc(casa('ana'), { members: [] }));
  await assertFails(updateDoc(casa('ana'), { members: ['caio'] }));
  await assertFails(updateDoc(casa('ana'), { members: ['ana', 'caio'] }));
  await assertFails(updateDoc(casa('ana'), { members: ['ana'], createdAt: serverTimestamp() }));
});

test('casa vazia não recebe ninguém', async () => {
  await assertSucceeds(updateDoc(casa('ana'), { members: arrayRemove('ana') }));
  await assertFails(entrar('bia'));
});

test('convite de quem não está mais na casa não vale', async () => {
  await assertSucceeds(entrar('bia'));
  await semRegras((d) => updateDoc(doc(d, 'invites', CONVITE), { used: false }));
  await assertSucceeds(updateDoc(casa('bia'), { members: arrayRemove('ana') }));
  await assertFails(entrar('caio'));
});

// a v26 removida sai com o mesmo arrayRemove de si mesma: não muda nada e precisa passar para ela conseguir sair
test('já removido: o "sair" passa sem mudar nada, e só isso', async () => {
  await assertSucceeds(updateDoc(casa('bia'), { members: arrayRemove('bia') }));
  await semRegras(async (d) => assert.deepEqual((await getDoc(doc(d, 'households', CASA))).data().members, ['ana']));
  await assertFails(getDoc(casa('bia')));
  await assertFails(updateDoc(casa(null), { members: arrayRemove('bia') }));
  await assertFails(updateDoc(casa('bia'), { members: arrayRemove('ana') }));
});

test('sair apaga o convite antes: membro apaga, estranho não', async () => {
  await assertFails(deleteDoc(doc(db('caio'), 'invites', CONVITE)));
  await assertSucceeds(deleteDoc(doc(db('ana'), 'invites', CONVITE)));
  await assertFails(entrar('bia'));
});
