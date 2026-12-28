"""Lighting presets for the What If backgrounds. Soft, so the approved PNG sprites keep their colours."""
import stage
stage.LIGHT.update({
    'dorm': dict(lights=[((.2, -.8), (1, .93, .78), .55)], tint=((1.03, 1.0, .96), .14), halo=('dark', .24, .55), feet=930),
    'dorm_night': dict(lights=[((.8, -.2), (.55, .7, 1), .8), ((-.7, -.4), (.8, .6, 1), .5)], tint=((.9, .76, .8), .4), cap=.94, halo=('dark', .4, .6), feet=930),     # warmer than the room: a blue tint turned pale faces white
    'yard': dict(lights=[((.6, -.7), (1, .96, .8), .6)], tint=((1.03, 1.0, .95), .12), halo=('dark', .28, .55), feet=930),
    'cafe': dict(lights=[((.3, -.8), (1, .86, .6), .65)], tint=((1.06, .98, .9), .2), halo=('dark', .3, .55), feet=930),
    'garden': dict(lights=[((.8, -.5), (1, .82, .5), .7)], tint=((1.07, .98, .9), .18), halo=('dark', .26, .55), feet=930),
    **{n: dict(lights=[((.3, -.8), (1, .93, .8), .55)], tint=((1.03, 1.0, .96), .12), halo=('dark', .26, .55), feet=930) for n in ('mia_room', 'classroom', 'hallway', 'infirmary', 'canteen', 'village')},
    'rooftop': dict(lights=[((.0, -.3), (1, .66, .5), .7)], tint=((1.05, .94, .96), .24), halo=('dark', .3, .55), feet=930),
    'lab': dict(lights=[((.3, -.8), (.7, .82, 1), .7)], tint=((.94, .82, .88), .32), cap=.95, halo=('dark', .36, .6), feet=930),
    'yuki_room': dict(lights=[((.8, -.2), (.5, .85, 1), .7), ((-.8, -.2), (1, .5, .85), .6)], tint=((.95, .8, .88), .32), cap=.95, halo=('dark', .36, .6), feet=930),
    'dungeon': dict(lights=[((.8, -.3), (1, .66, .35), .7), ((-.8, -.3), (1, .66, .35), .6)], tint=((.98, .88, .92), .28), halo=('dark', .36, .6), feet=930),
    'castle': dict(lights=[((.6, -.5), (1, .7, .75), .7)], tint=((.99, .84, .86), .34), cap=.95, halo=('dark', .34, .6), feet=930),
})
