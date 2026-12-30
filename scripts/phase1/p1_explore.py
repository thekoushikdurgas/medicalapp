import csv
want = 'IAM-01 IAM-02 IAM-05 IAM-06 ONB-04 ONB-05 CRD-02 CRD-03 ORD-04 ORD-05 INV-03 INV-05 INV-06 INV-11 FIN-03 FIN-04 DLV-06 DLV-10 GOV-01 GOV-03 GOV-07 PUB-03 PUB-04'.split()
for x in csv.DictReader(open('docs/requirements/functional-requirements.csv', encoding='utf-8')):
    if x['req_id'][3:] in want:
        print(x['req_id'], '|', x['title'])
rows = list(csv.DictReader(open('docs/requirements/role-permission-matrix.csv', encoding='utf-8')))
print(list(rows[0].keys()))
for x in rows:
    if 'CAP-33' in list(x.values())[0] or 'CAP-33' in str(x.values())[:40]:
        print(x)
