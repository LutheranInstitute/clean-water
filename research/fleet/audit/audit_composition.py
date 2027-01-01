"""Read-only scope probes of pinned package, not design or commissioning."""
from pathlib import Path
import hashlib
import inspect
import json
from aguaclara.design.plant import Plant
from aguaclara.design.filter import Filter
from aguaclara.design.ent_floc import EntTankFloc

HERE=Path(__file__).resolve().parent
def source_hash(obj):return hashlib.sha256(Path(inspect.getfile(obj)).read_bytes()).hexdigest()

plant=Plant()
children=[type(x).__name__ for x in plant.subcomponents]
etf=[type(x).__name__ for x in plant.etf.subcomponents]
sed=[type(x).__name__ for x in plant.sed.subcomponents]
checks={
 'parent_only_two_assembled_children': children==['EntTankFloc','Sedimentor'],
 'entrance_children_no_cdc': etf==['EntranceTank','Flocculator','LFOM'],
 'sedimentor_children': sed==['SedimentationTank','SedimentationChannel'],
 'plant_no_cdc_attr':not hasattr(plant,'cdc'),
 'plant_no_filter_attr':not hasattr(plant,'filter'),
 'entrance_no_cdc_attr':not hasattr(plant.etf,'cdc'),
}
filter=Filter()
probes={}
for attr in ('n_tanks','flow_rate_per_tank'):
    try:
        getattr(filter,attr)
        probes[attr]='no exception'
    except Exception as e:
        probes[attr]=type(e).__name__
for attr,exc in probes.items():checks['filter_'+attr+'_current_exception_reproduced']=(exc=='DimensionalityError')
# Additional static defect independent of the dimensionality blocker: n_tanks is a
# property but flow_rate_per_tank calls it with parentheses. Do not patch it here.
checks['tank_property_called_like_method_in_source']=isinstance(Filter.n_tanks,property) and 'self.n_tanks()' in inspect.getsource(Filter.flow_rate_per_tank.fget)
report={
 'schema':'osw.clean-water.audit-composition/0.1',
 'scope':'pinned source composition and two known runtime exceptions only',
 'checks':checks,
 'passed':sum(checks.values()),'total':len(checks),
 'tree':{'Plant':children,'EntTankFloc':etf,'Sedimentor':sed},
 'filter_exception_classes':probes,
 'source_sha256':{'plant.py':source_hash(Plant),'ent_floc.py':source_hash(EntTankFloc),'filter.py':source_hash(Filter)},
 'composition_result':'HOLD full-plant computational integration claim; unsupported components absent from assembly and filter properties fail',
 'authority_granted':'none','empirical_validation':False,'potability':'unverified',
}
(HERE/'composition_receipt.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
if not all(checks.values()):raise SystemExit(1)
