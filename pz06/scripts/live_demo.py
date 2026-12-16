import httpx,json
base='http://127.0.0.1:8000'
def main():
    with httpx.Client(base_url=base,trust_env=False) as client:
        def req(method,path,**kw):
            r=client.request(method,path,**kw)
            try: data=r.json()
            except ValueError: data=r.text
            print(method,path,r.status_code,json.dumps(data,ensure_ascii=False),flush=True)
            return r
        data=dict(sale_date='2026-01-15',month='2026-01',revenue='1000.00',cost='600.00',orders_count=5,manager_id=2,product_id=1)
        r=req('POST','/sales',json=data); i=r.json()['id']
        req('GET',f'/sales/{i}'); req('PUT',f'/sales/{i}',json={'cost':500}); req('POST','/sales',json=data|{'revenue':0}); req('DELETE','/managers/2')
        req('DELETE',f'/sales/{i}'); req('GET',f'/sales/{i}')
        req('POST','/kpi/calculate/2026-01')
if __name__=='__main__': main()
