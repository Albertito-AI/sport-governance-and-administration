"""Harbour Hall teaching model. Whole credits, no future receipts in cleared cash."""
from argparse import ArgumentParser


def compare(stock, free, cleared, shuttle, sessions):
    if any(type(x) is not int or x<0 for x in (stock,free,cleared,shuttle,sessions)):
        raise ValueError('Give nonnegative whole counts and prices.')
    if stock>180 or free>10 or sessions>10:
        raise ValueError('The exercise allows 180 local, ten free and ten court sessions.')
    short = 240-stock-free
    loans = min(short,100)
    new = short-loans
    cost = 2*loans + 6*new + shuttle
    clubs = min(8,max(0,sessions-2))
    return (clubs,40*clubs+1000,loans,new,cost,cleared-cost,
            cost<=cleared and clubs>=6)


def controls():
    assert compare(180,0,420,0,10)==(8,1320,60,0,120,300,True)
    assert compare(150,0,420,260,8)==(6,1240,90,0,440,-20,False)
    assert compare(150,10,420,260,8)==(6,1240,80,0,420,0,True)
    assert not compare(150,9,420,260,8)[-1]
    assert not compare(150,10,420,260,7)[-1]
    assert compare(150,0,660,260,8)[5]==220
    for stock in range(181):
        for free in range(11):
            due=compare(stock,free,420,260,8)[4]
            need=240-stock-free
            assert due==min(2*i+6*(need-i)+260 for i in range(min(100,need)+1))
    print('Six boundaries and 1,991 purchase comparisons passed.')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for name,default in [('stock',150),('free',10),('cleared',420),('shuttle',260),('sessions',8)]:
        p.add_argument('--'+name,type=int,default=default)
    p.add_argument('--check',action='store_true')
    args=vars(p.parse_args())
    if args.pop('check'):
        controls()
    else:
        try:
            clubs,gross,loan,new,total,margin,possible=compare(**args)
        except ValueError as exc:
            p.error(str(exc))
        print('Proposed club slots',clubs,'and two final slots. Gross booking credits',gross)
        print('Paid loans',loan,'New purchases',new,'Current cost',total,'Cash after costs',margin)
        print('Count and cash tests passed.' if possible else 'Plan fails at least one test.')
        print('Check consecutive slots, authority, return terms, access and actual issue separately.')
