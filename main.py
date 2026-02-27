from __future__ import annotations
from dataclasses import dataclass

@dataclass(frozen=True, slots=True)
class CoffeeOrder:
    base: str; size: str; milk: str = "none"; syrups: tuple[str, ...] = ()
    sugar: int = 0; iced: bool = False; price: float = 0.0; description: str = ""
    def __str__(self) -> str: return self.description or f"Order — {self.price:.2f} ₽"

class CoffeeOrderBuilder:
    """Fluent-билдер: base(espresso|americano|latte|cappuccino), size(small|medium|large),
    milk(none|whole|skim|oat|soy), syrups(макс 4), sugar(0-5), iced.
    Цена = basexsize_mult + milk + 40xсиропы + 0.2*iced."""
    BP = {"espresso":200,"americano":250,"latte":300,"cappuccino":320}
    SM = {"small":1.0,"medium":1.2,"large":1.4}
    ME = {"none":0,"whole":30,"skim":30,"oat":60,"soy":50}

    def __init__(self) -> None:
        self._b: str|None=None; self._sz: str|None=None; self._m="none"
        self._sy: list[str]=[]; self._su=0; self._ic=False

    def set_base(self, v: str) -> CoffeeOrderBuilder:
        if v not in self.BP: raise ValueError(f"Invalid base: {v}")
        self._b=v; return self

    def set_size(self, v: str) -> CoffeeOrderBuilder:
        if v not in self.SM: raise ValueError(f"Invalid size: {v}")
        self._sz=v; return self

    def set_milk(self, v: str) -> CoffeeOrderBuilder:
        if v not in self.ME: raise ValueError(f"Invalid milk: {v}")
        self._m=v; return self

    def add_syrup(self, v: str) -> CoffeeOrderBuilder:
        if v not in self._sy:
            if len(self._sy)>=4: raise ValueError("Max 4 syrups")
            self._sy.append(v)
        return self

    def set_sugar(self, v: int) -> CoffeeOrderBuilder:
        if not 0<=v<=5: raise ValueError("Sugar 0..5")
        self._su=v; return self

    def set_iced(self, v: bool=True) -> CoffeeOrderBuilder: self._ic=v; return self

    def clear_extras(self) -> CoffeeOrderBuilder:
        self._m="none"; self._sy=[]; self._su=0; self._ic=False; return self

    def build(self) -> CoffeeOrder:
        if not self._b: raise ValueError("base is required")
        if not self._sz: raise ValueError("size is required")
        p = round(self.BP[self._b]*self.SM[self._sz]+self.ME[self._m]+40*len(self._sy)+(0.2 if self._ic else 0),2)
        d = [f"{self._sz} {self._b}"]
        if self._m!="none": d.append(f"with {self._m} milk")
        if self._sy: d.append("+"+", ".join(self._sy))
        if self._ic: d.append("(iced)")
        if self._su: d.append(f"{self._su} tsp sugar")
        return CoffeeOrder(self._b,self._sz,self._m,tuple(self._sy),self._su,self._ic,p," ".join(d))

if __name__=="__main__":
    o=CoffeeOrderBuilder().set_base("latte").set_size("medium").set_milk("oat").add_syrup("vanilla").set_sugar(2).set_iced().build()
    assert o.base=="latte" and o.milk=="oat" and o.syrups==("vanilla",) and o.price>0 and "latte" in str(o)
    b=CoffeeOrderBuilder().set_base("espresso").set_size("small"); o1=b.build()
    b.set_size("large").set_milk("soy").add_syrup("caramel"); o2=b.build()
    assert o1.size=="small" and o1.milk=="none" and o2.size=="large" and o2.price>o1.price
    for f in [lambda:CoffeeOrderBuilder().set_size("small").build(),lambda:CoffeeOrderBuilder().set_base("latte").build()]:
        try: f(); assert False
        except ValueError: pass
    try: CoffeeOrderBuilder().set_sugar(6); assert False
    except ValueError: pass
    try:
        b=CoffeeOrderBuilder().set_base("latte").set_size("small")
        for s in "abcde": b.add_syrup(s)
        assert False
    except ValueError: pass
    b=CoffeeOrderBuilder().set_base("americano").set_size("small").add_syrup("v"); p=b.build().price; b.add_syrup("v")
    assert b.build().price==p and len(b.build().syrups)==1
    b=CoffeeOrderBuilder().set_base("cappuccino").set_size("small"); h=b.build().price
    assert abs(b.set_iced().build().price-h-0.2)<1e-9
    c=CoffeeOrderBuilder().set_base("latte").set_size("large").set_milk("oat").add_syrup("v").set_sugar(3).set_iced().clear_extras().build()
    assert c.milk=="none" and c.syrups==() and c.sugar==0 and not c.iced
    print("All tests passed")