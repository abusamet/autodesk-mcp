# Automation Workflows

1. **Plot to plan:** route_command → autocad_plot_layout → autocad_floor_plan → quantity_takeoff → boq_export.
2. **BIM package:** revit_schedule (door/window) → revit_ifc_json → navis_clash_parse → acc_issue_log.
3. **Manufacturing:** fusion_part_spec → fusion_bom → fusion_cam_summary → script_generate(fusion_python).
4. **Civil:** civil_alignment → civil_profile → civil_earthwork.
5. **M&E:** scene_manifest → arnold_render_settings → shotgrid_pipeline.
