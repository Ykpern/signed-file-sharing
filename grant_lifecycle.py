"""Revocation-aware grant lifecycle with expiry and tamper handling."""

from dataclasses import dataclass

@dataclass
class Grant:
    name:str
    expiry:int
    revoked:bool=False
    def state(self, now, valid_signature=True):
        if not valid_signature: return "invalid"
        if self.revoked: return "revoked"
        if now>=self.expiry: return "expired"
        return "active"

class Registry:
    def __init__(self):
        self.grants={}
    def create(self,name,expiry):
        if name in self.grants: raise ValueError("Duplicate grant")
        self.grants[name]=Grant(name,expiry)
    def revoke(self,name):
        self.grants[name].revoked=True

def analyze(data):
    registry,rows=Registry(),[]
    for grant in data["grants"]:
        registry.create(grant["name"],grant["expires"])
        status=registry.grants[grant["name"]].state(grant["now"],not grant.get("tamper",False))
        rows.append({"name":grant["name"],"status":status})
    active=[r["name"] for r in rows if r["status"]=="active"]
    for name in active: registry.revoke(name)
    return {"grants":rows,"revoked_after_review":active,"remaining_active":sum(not g.revoked and any(r["name"]==g.name and r["status"]=="active" for r in rows) for g in registry.grants.values())}
