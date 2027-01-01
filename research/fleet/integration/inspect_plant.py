"""Structure-only probe of pinned AguaClara. No equipment outputs, no operations."""
import hashlib, inspect, json, pathlib, platform
from aguaclara.design.plant import Plant
from aguaclara.design.filter import Filter
from aguaclara.design.ent_floc import EntTankFloc
from aguaclara.core import physchem
from pint.errors import DimensionalityError

def named_children(x): return [type(c).__name__ for c in x.subcomponents]

def probe():
 p=Plant()
 components=named_children(p)
 entrance=named_children(p.etf)
 sediment=named_children(p.sed)
 filter_errors={}
 for attr in ('n_tanks','flow_rate_per_tank'):
  try: getattr(Filter(),attr); filter_errors[attr]='no_exception'
  except (DimensionalityError, TypeError) as e: filter_errors[attr]=type(e).__name__
 observed=dict(plant_children=components,entrance_children=entrance,sediment_children=sediment,default_cdc_attribute=hasattr(p,'cdc'),default_filter_attribute=hasattr(p,'filter'),filter_property_result=filter_errors)
 tests={
  'actual_plant_composition_recorded':components==['EntTankFloc','Sedimentor'],
  'actual_entrance_composition_recorded':entrance==['EntranceTank','Flocculator','LFOM'],
  'actual_sediment_composition_recorded':sediment==['SedimentationTank','SedimentationChannel'],
  'missing_default_cdc_observed':not observed['default_cdc_attribute'],
  'missing_default_filter_observed':not observed['default_filter_attribute'],
  'filter_n_tanks_dimensional_error_reproduced':filter_errors['n_tanks']=='DimensionalityError',
  'filter_flow_per_tank_dimensional_error_reproduced':filter_errors['flow_rate_per_tank']=='DimensionalityError',
 }
 return dict(scope='software structural observations; passes mean reproducible findings, not healthy or validated plant',source_revision_expected='9bfaaa4e33550382e060ff0e467d9794faea76c8',source_hashes={cls.__name__:hashlib.sha256(pathlib.Path(inspect.getfile(cls)).read_bytes()).hexdigest() for cls in (Plant,Filter,EntTankFloc)},observed=observed,checks=tests,passed=sum(tests.values()),total=len(tests),python=platform.python_version(),full_plant_ready=False,authority_granted='none',potability='unverified')

if __name__=='__main__':
 data=probe(); print(json.dumps(data,indent=2)); raise SystemExit(0 if data['passed']==data['total'] else 1)
