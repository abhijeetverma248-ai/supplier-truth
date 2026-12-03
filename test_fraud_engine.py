from fraud_engine import score_invoice, DEMO_INVOICES
def test_demo():
    r = [score_invoice(i) for i in DEMO_INVOICES]
    assert r[0]['decision'] == 'APPROVE', r[0]
    assert r[1]['decision'] == 'REVIEW', r[1]
    assert r[2]['decision'] == 'BLOCK', r[2]
    assert r[2]['truth_score'] < 60
    print('All 3 demo invoices pass: APPROVE / REVIEW / BLOCK')
if __name__ == '__main__':
    test_demo()
