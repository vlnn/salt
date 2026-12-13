import rays_tool


def test_the_ray_trees_are_made_from_the_rules_as_they_stand():
    on_disk = rays_tool.TARGET.read_text()

    assert on_disk == rays_tool.source(), (
        "game/land/rays.zf should be what tools/rays.py makes from rules.zf now; run it again"
    )
