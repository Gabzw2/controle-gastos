#!/usr/bin/python3
"""Gera app/src/main/assets/mascotes/catalogo.json (67 skins) a partir de TABELA + <skin>_rig.json (perfil, voa).
Uso: /usr/bin/python3 tools/mascotes/gerar_catalogo.py"""
import json, os, sys
RAIZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
ASS = os.path.join(RAIZ, "app/src/main/assets/mascotes")

# especie: (nome, [(skin, nome, personalidade, descricao)])
T = {
 "pato": ("Pato", [
  ("classico", "Pato", "fofo", "Quá! Cada centavo guardado vale uma boa nadada."),
  ("detetive", "PatoDetetive", "detetive", "Investiga cada centavo sumido da sua carteira."),
  ("psicopato", "Psicopato", "sombrio", "Sorri torto quando você gasta sem planejar. Quá-quá-quá."),
  ("jason", "PatoJason", "sombrio", "Aparece de surpresa quando a fatura estoura."),
  ("pirata", "Pato Pirata", "pirata", "Caça tesouros escondidos no seu orçamento."),
  ("ricaco", "Pato Ricaço", "nobre", "Cartola na cabeça e saldo no azul, como manda a etiqueta."),
  ("chapeu_palha", "Pato Chapéu de Palha", "alegre", "Zarpa rumo à reserva de emergência e nunca deixa faltar comida na despensa."),
  ("espadachim", "Pato Espadachim", "furtivo", "Corta gasto supérfluo com um golpe só. Sem desperdício, sem barulho."),
  ("punho_fogo", "Pato Punho de Fogo", "bravo", "Esquenta quando vê taxa escondida e queima a fatura no soco."),
  ("aventureiro", "Pato Aventureiro", "alegre", "Mapa na mão: explora promoções e volta sempre com troco."),
  ("ninja_folha", "Pato Ninja da Folha", "furtivo", "Treina todo dia para fazer o dinheiro render sem ninguém notar."),
  ("cacador", "Pato Caçador", "sombrio", "Caça assinatura esquecida na calada da noite."),
  ("cosmico", "Pato Cósmico", "sonhador", "Flutua entre as estrelas planejando a aposentadoria em órbita."),
 ]),
 "pinguim": ("Pinguim", [
  ("classico", "Pinguim", "fofo", "Guarda cada moedinha no gelo para o dia de chuva."),
  ("imperador", "Pinguim Imperador", "nobre", "Reina sobre o orçamento com coroa de ouro e pulso firme."),
  ("surfista", "Pinguim Surfista", "descolado", "Pega onda, mas nunca deixa o saldo afundar."),
  ("nerd", "Pinguim Nerd", "nerd", "Calcula juros compostos até no sono."),
  ("natal", "Pinguim Noel", "festivo", "Lembra que presente bom cabe no orçamento."),
  ("cosmico", "Pinguim Cósmico", "sonhador", "Desliza num iceberg orbital e mantém a reserva em gravidade zero."),
 ]),
 "dragao": ("Dragão", [
  ("classico", "Dragão Verde", "fofo", "Cospe fogo só em quem esquece de anotar o gasto."),
  ("fogo", "Dragão de Fogo", "bravo", "Queima a fatura inteira antes que ela queime você."),
  ("gelo", "Dragão de Gelo", "calmo", "Mantém a calma e congela gastos supérfluos."),
  ("tesouro", "Dragão do Tesouro", "nobre", "Guardião do cofre: cada moeda tem dono."),
  ("sombrio", "Dragão Sombrio", "sombrio", "Vigia suas dívidas na escuridão."),
  ("negro", "Dragão Negro", "sombrio", "Dorme em cima do cofre e só acorda pra cortar gasto."),
  ("cosmico", "Dragão Cósmico", "sonhador", "Observa os planetas e projeta o seu patrimônio a anos-luz de distância."),
  ("safira", "Dragão Safira", "nobre", "Mora num palácio entre as nuvens e só aceita investimento de primeira linha."),
  ("celestial", "Dragão Celestial", "calmo", "Serpente das nuvens: paira acima das contas e enxerga o ano inteiro."),
  ("bambu", "Dragoa do Bambu", "calmo", "Cresce devagar como o bambu: poupança firme, sem pressa e sem susto."),
 ]),
 "slime": ("Slime", [
  ("classico", "Slime Verde", "fofo", "Fofo e molenga: gruda em cada centavo que você economiza."),
  ("azul", "Slime Azul", "timido", "Tímido, mas fica vermelho (azul?) toda vez que a fatura chega."),
  ("rei", "Rei Slime", "nobre", "Reina sobre o orçamento e decreta: sem gasto supérfluo neste reino!"),
  ("metal", "Slime de Metal", "convencido", "Raro e veloz: some com a sua grana antes de você piscar... ou será que ele investe?"),
  ("moedas", "Slime Cofrinho", "poupador", "Poupador nato: engole moedinhas e só devolve com juros."),
  ("cosmico", "Slime Galáxia", "sonhador", "Mora numa poça de galáxia e transforma trocado em constelação."),
  ("trovao", "Slime Trovão", "bravo", "Dá choque na hora de passar o cartão sem pensar."),
  ("vampiro", "Slime Vampiro", "sombrio", "Suga juros abusivos antes que eles sugem você."),
  ("doce", "Slime Doce", "fofo", "Adora doce, mas só compra quando cabe na meta do mês."),
 ]),
 "unicornio": ("Unicórnio", [
  ("classico", "Unicórnio Arco-íris", "fofo", "Cada centavo poupado vira um arco-íris."),
  ("sombrio", "Unicórnio Sombrio", "sombrio", "Assombra as suas compras por impulso."),
  ("princesa", "Unicórnio Princesa", "nobre", "Realeza que sabe o preço de cada joia."),
  ("cosmico", "Unicórnio Cósmico", "sonhador", "Sonha com uma reserva de emergência estelar."),
  ("dourado", "Unicórnio de Ouro", "rico", "Raro, rico e investindo em cristais."),
 ]),
 "gato": ("Gato", [
  ("classico", "Gato Laranja", "fofo", "Cochila em cima do cofrinho e só acorda pra economizar."),
  ("ninja", "Gato Ninja", "furtivo", "Some com os gastos supérfluos sem fazer barulho."),
  ("mago", "Gato Mago", "sabio", "Transforma sobras do mês em investimento, num passe de mágica."),
  ("sorte", "Gato da Sorte", "sortudo", "Acena pra cada moeda que entra na conta."),
  ("pirata", "Gato Pirata", "pirata", "Caça tesouros e promoções pelos sete mares do mercado."),
  ("corvo", "Gato Corvo", "sombrio", "Observa de longe os gastos a prazo e avisa com um miado sinistro."),
  ("vendado", "Gato Vendado", "convencido", "Nem precisa olhar o extrato: já sabe onde o dinheiro vazou."),
  ("ghoul", "Gato Ghoul", "sombrio", "Frequenta cafeteria à meia-noite, mas só pede o café da promoção."),
  ("cosmico", "Gato Cósmico", "sonhador", "Caminha pelos telhados da lua contando as estrelas do seu saldo."),
 ]),
 "cachorro": ("Cachorro", [
  ("caramelo", "Vira-lata Caramelo", "fofo", "Patrimônio nacional: leal, fofo e sempre de olho no troquinho."),
  ("policial", "Cão Fiscal", "detetive", "Fiscaliza cada gasto e farejou aquele delivery escondido."),
  ("chef", "Cão Chef", "alegre", "Cozinha em casa e economiza com gosto."),
  ("astronauta", "Cão Astronauta", "sonhador", "Sonha alto: a meta de economia é a Lua."),
  ("dalmata", "Dálmata Investidor", "nobre", "Gravata, maleta e juros compostos: nobre até no latido."),
  ("copiador", "Cão Copiador", "furtivo", "Copia o jeito de quem poupa bem e repete até virar hábito."),
  ("javali", "Cão Javali", "bravo", "Investe de cabeça baixa e não desvia da meta nem na montanha."),
  ("cosmico", "Cão Cósmico", "sonhador", "Passeia na lua e guarda cada poeira estelar no cofrinho."),
 ]),
 "coruja": ("Coruja", [
  ("classico", "Coruja Sábia", "fofo", "Sabe que o segredo é guardar antes de gastar."),
  ("contadora", "Coruja Contadora", "nerd", "Fecha o balanço até no sono. Nenhum centavo escapa."),
  ("noturna", "Coruja da Noite", "calmo", "Calma de madrugada: pensa duas vezes antes de comprar."),
  ("feiticeira", "Coruja Feiticeira", "mistico", "Faz o dinheiro render com um toque de mágica."),
  ("neve", "Coruja das Neves", "fofo", "Mantém o orçamento fresquinho e a reserva geladinha."),
  ("cosmica", "Coruja Cósmica", "sonhador", "Pousa na árvore-mundo e lê o futuro das suas finanças nas estrelas."),
 ]),
 "raposa": ("Raposa", [
  ("nove_caudas", "Raposa de Nove Caudas", "mistico", "Cada cauda guarda uma reserva: nove jeitos de o dinheiro render."),
 ]),
}

def main():
    esp = []
    n = 0
    for eid, (enome, skins) in T.items():
        out = []
        for sid, nome, pers, desc in skins:
            rig = json.load(open(f"{ASS}/sprites/{eid}/{sid}_rig.json"))
            perfil = rig.get("perfil", "quadrupede")
            voa = rig.get("voa", True)  # sem o campo: quem tem asa voa (dragao/negro)
            out.append({"id": sid, "nome": nome, "descricao": desc, "personalidade": pers,
                        "sprite": f"mascotes/sprites/{eid}/{sid}", "tema": f"{eid}_{sid}", "perfil": perfil, "voa": voa})
            n += 1
        esp.append({"id": eid, "nome": enome, "skins": out})
    json.dump({"especies": esp}, open(f"{ASS}/catalogo.json", "w"), ensure_ascii=False, indent=2)
    open(f"{ASS}/catalogo.json", "a").write("\n")
    print("skins:", n)

main()
