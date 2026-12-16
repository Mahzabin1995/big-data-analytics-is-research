"""Optional extrapolation extension: fit log1p counts on complete past years only."""
import math
from statistics import mean

def fit_loglinear(points):
    x=[float(y) for y,n in points]; z=[math.log1p(n) for y,n in points]
    if len(x)<2 or len(set(x))!=len(x) or any(n<0 for _,n in points):
        raise ValueError("Require >=2 unique years and nonnegative counts")
    mx,mz=mean(x),mean(z)
    slope=sum((a-mx)*(b-mz) for a,b in zip(x,z))/sum((a-mx)**2 for a in x)
    return mx,mz,slope

def prediction(fit,year):
    mx,mz,slope=fit
    return max(0.,math.expm1(mz+slope*(year-mx)))

def forecast(annual_rows,last_complete_year,horizon=3,holdout=2):
    if not 1<=horizon<=5 or holdout<1: raise ValueError("Invalid horizon/holdout")
    points=[(r["year"],r["articles"]) for r in annual_rows if r["year"]<=last_complete_year]
    if len(points)<holdout+3: raise ValueError("At least 3 training years plus holdout required")
    if points[-1][0]!=last_complete_year: raise ValueError("Completion year not in corpus range")
    train,test=points[:-holdout],points[-holdout:]
    f=fit_loglinear(train)
    eval_rows=[{"year":y,"actual":n,"loglinear_prediction":prediction(f,y),
                "naive_last_train":train[-1][1]} for y,n in test]
    mae=mean(abs(r["actual"]-r["loglinear_prediction"]) for r in eval_rows)
    naive=mean(abs(r["actual"]-r["naive_last_train"]) for r in eval_rows)
    final=fit_loglinear(points)
    return dict(status="exploratory_only",training_years=[y for y,n in train],
                holdout=eval_rows,mae=mae,naive_mae=naive,last_complete_year=last_complete_year,
                projected=[{"year":y,"estimated_articles":prediction(final,y)}
                           for y in range(last_complete_year+1,last_complete_year+horizon+1)])
