import json, sys
S = r'C:\Users\Ebcon\Desktop\LucasIvanovCosta\Busca\exportacoes\saida\extracao'
est = json.load(open(S + r'\estudos_extraidos.json', encoding='utf-8'))
antes = {e['id']: e for e in json.load(open(S + r'\estudos_extraidos_antes_50.json', encoding='utf-8'))}
ini, fim = int(sys.argv[1]), int(sys.argv[2])
sai = [e for e in est if e.get('base_extracao') == 'texto_completo' and e['texto_completo'].get('correcao_da_classificacao')]
excl = {'E0392', 'E0360', 'E0314', 'E0070', 'E0447'}
sai = [e for e in sai if e['id'] not in excl]
print(len(sai), 'com correcao (sem os 5 excluidos)')
for e in sai[ini:fim]:
    a = antes.get(e['id'], e)
    print('\n###', e['id'], '| fase:', a['fase'], '| tarefa:', a['tarefa'], '| abord:', a['abordagens'], '| modelo:', a['modelo_categoria'])
    print(e['texto_completo']['correcao_da_classificacao'][:620])
