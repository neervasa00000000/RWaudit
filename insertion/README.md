# Insertion

`rw_04_insert_synthetic.py` is the unchanged placement implementation used by
the held-out pipeline. `archive/` preserves the original sampler and orchestration
sources as provenance; their surrounding private Guard checkout is required to
execute those historical entry points.

The portable `insert.py` wrapper calls the same `place` function. Supply a private
PDF and private slot CSV with `doc_index,page,x0,y0,x1,y1,font_family,font_style,
font_size,slot_type,room_pt`. Set the Census/font environment variables from the
root README. For example:

```bash
python insertion/insert.py private.pdf --slots private_slots.csv --out data_raw/new/inserted.pdf --salt-file data_raw/new-salt.bin
```

Use `--unrestricted` only for a separately declared no-fit control. The wrapper
refuses an existing output. All PDFs and salts must stay private. New output
identifiers use HMAC-SHA256; historical published identifiers retain their
original salted-SHA256 scheme, and cannot be matched without the excluded salt.
Seeds and draw limits are explicit in `seeds.json`. Seeds alone do not reconstruct
the accepted 422 slots without the private document/slot mapping.
