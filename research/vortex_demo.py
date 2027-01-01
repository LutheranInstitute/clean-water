"""Educational normalized steady rotation; no physical installation or potability claim."""
import json
import math

def velocity(x, y, omega):
    return -omega*y, omega*x

def pressure(x, y, omega, rho):
    return rho * omega**2 * (x*x+y*y)/2

def verify(omega=1.5, rho=1.0, h=1e-4):
    # Finite differences on synthetic, dimensionless coordinates.
    checks = {"divergence": True, "acceleration": True, "pressure_balance": True, "laplacian": True}
    points = [(0.0,0.0), (0.25,-0.25), (0.4,0.1), (-0.2,0.6)]
    def near(a,b):
        return math.isclose(a,b,abs_tol=1e-6,rel_tol=1e-6)
    for x,y in points:
        u,v = velocity(x,y,omega)
        xp,xm = velocity(x+h,y,omega), velocity(x-h,y,omega)
        yp,ym = velocity(x,y+h,omega), velocity(x,y-h,omega)
        ux,vx = [(a-b)/(2*h) for a,b in zip(xp,xm)]
        uy,vy = [(a-b)/(2*h) for a,b in zip(yp,ym)]
        ax,ay = u*ux+v*uy, u*vx+v*vy
        px=(pressure(x+h,y,omega,rho)-pressure(x-h,y,omega,rho))/(2*h)
        py=(pressure(x,y+h,omega,rho)-pressure(x,y-h,omega,rho))/(2*h)
        lap = [(xp[i]+xm[i]+yp[i]+ym[i]-4*(u,v)[i])/h**2 for i in range(2)]
        checks["divergence"] &= near(ux+vy,0)
        checks["acceleration"] &= near(ax,-omega**2*x) and near(ay,-omega**2*y)
        checks["pressure_balance"] &= near(ax+px/rho,0) and near(ay+py/rho,0)
        checks["laplacian"] &= all(near(q,0) for q in lap)
    return checks

if __name__ == "__main__":
    result = {str(w):verify(w) for w in (0.0,0.5,1.5,-2.0)}
    count = sum(sum(checks.values()) for checks in result.values())
    print(json.dumps({"scope":"synthetic mathematical lesson only","cases":result,"passed":count,"total":16,"empirical_validation":False,"potability":"unverified","authority_granted":"none"},indent=2))
    if count != 16:
        raise SystemExit(1)
