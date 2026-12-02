# -*- coding: utf-8 -*-
"""用法：python .workbuddy/run_batch.py <first_page> <last_page> <.workbuddy/batches/bXX_YYY.py>"""
import sys, os, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import batch_common

if __name__ == "__main__":
    first, last, path = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    spec = importlib.util.spec_from_file_location("batch_mod", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    prefix = getattr(mod, "PREFIX", "pages_%03d_%03d" % (first, last))
    batch_common.render(mod.PAGES, first, last, out_prefix=prefix,
                        extra=getattr(mod, "EXTRA", None))
