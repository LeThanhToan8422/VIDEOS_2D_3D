"""Lighting presets (rim lights / tint / halo) for the Tây Du Ký backgrounds. Import once before using stage.shot."""
import stage
# direction vectors point TOWARD the light in screen space
stage.LIGHT.update({
 'lab': dict(lights=[((-.85, -.3), (1, .72, .38), .8), ((.85, -.15), (.35, .9, 1), .9)], tint=((.78, .86, 1.05), .50), halo=('dark', .35, .55), feet=880, cap=.86),
 'temple_morning': dict(lights=[((.75, -.55), (1, .93, .72), .85)], tint=((1.05, 1.0, .9), .22), halo=('dark', .30, .55), feet=880),
 'courtyard': dict(lights=[((.7, -.6), (1, .93, .72), .85)], tint=((1.05, 1.0, .9), .22), halo=('dark', .55, .6), feet=900),
 'mountain_road': dict(lights=[((-.7, -.6), (1, .95, .75), .8)], tint=((1.05, 1.0, .92), .20), halo=('dark', .25, .55), feet=900),
 'ngu_hanh_son': dict(lights=[((.95, -.15), (1, .72, .32), 1.0)], tint=((1.0, .82, .92), .35), halo=('dark', .60, .65), feet=880),
})
