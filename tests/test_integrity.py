from datetime import date
from decimal import Decimal as D
import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from src.models import Sale,User

@pytest.mark.parametrize('field,value',[('revenue',D('-1')),('cost',D('-1')),('orders_count',0)])
def test_checks(session,sample,field,value):
    user,product=sample
    data=dict(sale_date=date(2026,1,2),revenue=D('10'),cost=D('5'),orders_count=1,manager=user,product=product)
    data[field]=value
    session.add(Sale(**data))
    with pytest.raises(IntegrityError):session.commit()

def test_foreign_key_is_active(session,sample):
    assert session.execute(text('PRAGMA foreign_keys')).scalar()==1
    _,product=sample
    session.add(Sale(sale_date=date(2026,1,2),revenue=D('10'),cost=D('5'),orders_count=1,manager_id=99999,product=product))
    with pytest.raises(IntegrityError):session.commit()

def test_unique_username(session,sample):
    user,_=sample
    session.add(User(username=user.username,email='other@example.test',password_hash='TEST_DISABLED',role_id=user.role_id))
    with pytest.raises(IntegrityError):session.commit()
