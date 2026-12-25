"""Which downloaded model becomes which vehicle, and what each of its materials is."""
# atlas tiles: name -> (model key, material index, mode)
TILES = {
    'lights': ('7fd6e157', 2, ''), 'under': ('7fd6e157', 1, ''), 'hatch': ('055ff8a2', 0, 'paint'), 'hatchin': ('055ff8a2', 2, ''),
    'truck': ('3be03b6a', 2, ''), 'sportin': ('82fd2008', 9, ''), 'grill': ('82fd2008', 7, ''),
}
CARS = {
    'hatchback': dict(key='055ff8a2', nose='-x', size=(1.78, 1.5, 4.05), mats={0: 'texpaint:hatch', 1: 'glass', 2: 'tex:hatchin'}),
    'sedan': dict(key='7fd6e157', nose='-x', size=(1.83, 1.5, 4.72), mats={0: 'paint', 1: 'tex:under', 2: 'lights:lights', 3: 'flat:0x202224', 5: 'glass', 6: 'flat:0x101010', 7: 'flat:0x0c0d0e:.9', 8: 'flat:0x0a0b0c:.5'}),
    'estate': dict(key='c14f271c', nose='-z', size=(1.82, 1.5, 4.78), mats={0: 'paint', 1: 'flat:0xa01014:.2:0:tail', 2: 'flat:0x141618:.6', 3: 'flat:0xb4b9bd:.3:.7', 4: 'glass', 5: 'flat:0x55595d:.6', 6: 'flat:0xf2f5f7:.15:0:head', 7: 'glass', 8: 'flat:0x1a1b1d:.85'}),
    'suv': dict(key='2866efdf', nose='-x', size=(1.92, 1.72, 4.68), mats={0: 'tex:under', 1: 'lights:lights', 2: 'flat:0x101010', 3: 'flat:0x0c0d0e:.9', 4: 'flat:0x0a0b0c:.5', 5: 'glass', 6: 'paint'}),
    'ev': dict(key='c99e5445', nose='+z', size=(1.86, 1.57, 4.5), tall=1.1, mats={0: 'auto:paint:0xd01020:0x9aaac8', 1: 'glass', 2: 'lights:', 3: 'lights:', 4: 'flat:0xf0f0ec', 5: 'flat:0x08090a:.4', 6: 'auto'}),
    'sports': dict(key='82fd2008', nose='-x', size=(1.92, 1.2, 4.1), mats={0: 'tex:under', 1: 'drop', 2: 'flat:0xa0a4a8', 3: 'flat:0x101010', 4: 'lights:lights', 5: 'glass', 6: 'paint', 7: 'tex:grill', 8: 'paint', 9: 'tex:sportin', 10: 'flat:0xb4b9bd:.25:.8', 11: 'paint'}),
    'delivery': dict(key='f69de131', nose='+z', size=(2.05, 2.65, 6.0), cut=[[-.14, .75, -3, .14, 1.13, -2.8], [-.09, 1.28, 2.7, .09, 1.46, 2.85], [0, 1, 2.75, .3, 1.08, 2.85]], mats={0: 'flat:0x202020', 1: 'lights:', 2: 'auto', 3: 'paint', 4: 'auto', 5: 'auto:paint:0xd2d2d2', 6: 'glass', 7: 'flat:0x101010', 8: 'paint', 9: 'auto'}),
    'van': dict(key='f69de131', nose='+z', size=(1.98, 2.1, 5.0), wide=1.16, tall=.95, cut=[[-.14, .59, -2.5, .14, .9, -2.36], [-.09, 1.02, 2.3, .09, 1.16, 2.35], [0, .79, 2.3, .3, .86, 2.36]], mats={0: 'flat:0x202020', 1: 'lights:', 2: 'auto', 3: 'paint', 4: 'auto', 5: 'auto:paint:0xd2d2d2', 6: 'glass', 7: 'flat:0x101010', 8: 'paint', 9: 'auto'}),
    'truck': dict(key='3be03b6a', nose='-x', size=(2.5, 3.1, 7.4), mats={0: 'paint:-1.62', 1: 'flat:0x0c0d0e:.9', 2: 'tex:truck', 3: 'flat:0x0a0a0a', 4: 'lights:lights', 5: 'drop', 6: 'glass', 7: 'flat:0x17181a:.7', 8: 'flat:0x6d7276:.4:.6', 9: 'flat:0x8a8d90', 10: 'flat:0x101010'}),
}
