| task | file | bytes | tokens | AST nodes | success | n | mean steps |
|---|---|---:|---:|---:|---:|---:|---:|
| mountaincar-cont | tasks/mountaincar-cont.py | 20 | 11 | 15 | 100% | 500 | 150 |
| acrobot | tasks/acrobot.py | 22 | 13 | 18 | 91.6% | 500 | 85 |
| cartpole | tasks/cartpole.py | 25 | 14 | 19 | 100% | 500 | 500 |
| pendulum | tasks/pendulum.py | 29 | 20 | 25 | 64.8% | 500 | 200 |
| mountaincar | tasks/mountaincar.py | 37 | 25 | 30 | 100% | 500 | 105 |
| fetch-reach | tasks/fetch-reach.py | 26 | 17 | 22 | 100% | 500 | 30 |
| fetch-pick | tasks/fetch-pick.py | 66 | 52 | 58 | 100% | 500 | 25 |
| fetch-push | tasks/fetch-push.py | 101 | 81 | 104 | 100% | 500 | 18 |
| fetch-slide | tasks/fetch-slide.py | 319 | 238 | 304 | 95.8% | 500 | 28 |
| mw-drawer-close | tasks/mw-drawer-close.py | 23 | 13 | 17 | 99.8% | 500 | 43 |
| mw-window-close | tasks/mw-window-close.py | 28 | 19 | 25 | 100% | 500 | 279 |
| mw-button-press-topdown | tasks/mw-button-press-topdown.py | 30 | 21 | 25 | 100% | 500 | 254 |
| mw-reach | tasks/mw-reach.py | 31 | 21 | 26 | 100% | 500 | 236 |
| mw-window-open | tasks/mw-window-open.py | 31 | 21 | 25 | 100% | 500 | 61 |
| mw-drawer-open | tasks/mw-drawer-open.py | 35 | 25 | 29 | 100% | 500 | 135 |
| mw-door-open | tasks/mw-door-open.py | 43 | 34 | 32 | 100% | 500 | 168 |
| mw-push | tasks/mw-push.py | 62 | 48 | 56 | 100% | 500 | 98 |
| mw-peg-insert-side | tasks/mw-peg-insert-side.py | 66 | 53 | 61 | 100% | 500 | 146 |
| mw-pick-place | tasks/mw-pick-place.py | 68 | 54 | 62 | 100% | 500 | 144 |
| pusht | tasks/pusht.py | 257 | 185 | 228 | 100% | 500 | 117 |
| pusht-pixels | tasks/pusht-pixels.py | 360 | 251 | 305 | 99.4% | 500 | 113 |
| rs-Lift | tasks/rs-Lift.py | 49 | 36 | 40 | 100% | 500 | 87 |
| rs-PickPlaceCan | tasks/rs-PickPlaceCan.py | 118 | 88 | 98 | 100% | 500 | 147 |
| rs-Stack | tasks/rs-Stack.py | 128 | 95 | 116 | 100% | 500 | 126 |
| rs-NutAssemblySquare | tasks/rs-NutAssemblySquare.py | 265 | 208 | 253 | 96.4% | 500 | 144 |
| hand-rotz | tasks/hand-rotz.py | 340 | 145 | 177 | 89.8% | 500 | 48 |

Cruder and alternative programs (tasks/frontier), same seeds:

| task | file | bytes | success | n |
|---|---|---:|---:|---:|
| acrobot | tasks/frontier/acrobot_34.py | 34 | 94.4% | 500 |
| cartpole | tasks/frontier/cartpole_24.py | 24 | 91.4% | 500 |
| pendulum | tasks/frontier/pendulum_40.py | 40 | 67.8% | 500 |
| mountaincar | tasks/frontier/mountaincar_30.py | 30 | 22.2% | 500 |
| fetch-reach | tasks/frontier/fetch-reach_21.py | 21 | 2.4% | 500 |
| fetch-reach | tasks/frontier/fetch-reach_25.py | 25 | 3.2% | 500 |
| fetch-reach | tasks/frontier/fetch-reach_30.py | 30 | 100% | 500 |
| fetch-pick | tasks/frontier/fetch-pick_60.py | 60 | 81.8% | 500 |
| fetch-pick | tasks/frontier/fetch-pick_61.py | 61 | 87.4% | 500 |
| fetch-pick | tasks/frontier/fetch-pick_64.py | 64 | 92% | 500 |
| fetch-pick | tasks/frontier/fetch-pick_65.py | 65 | 95.4% | 500 |
| fetch-push | tasks/frontier/fetch-push_21.py | 21 | 5% | 500 |
| fetch-push | tasks/frontier/fetch-push_82.py | 82 | 35.2% | 500 |
| fetch-push | tasks/frontier/fetch-push_97.py | 97 | 99% | 500 |
| fetch-push | tasks/frontier/fetch-push_98.py | 98 | 99.6% | 500 |
| fetch-push | tasks/frontier/fetch-push_99.py | 99 | 99.6% | 500 |
| fetch-slide | tasks/frontier/fetch-slide_216.py | 216 | 70.2% | 500 |
| fetch-slide | tasks/frontier/fetch-slide_232.py | 232 | 77.8% | 500 |
| fetch-slide | tasks/frontier/fetch-slide_296.py | 296 | 91.8% | 500 |
| fetch-slide | tasks/frontier/fetch-slide_312.py | 312 | 95.6% | 500 |
| mw-drawer-close | tasks/frontier/mw-drawer-close_20.py | 20 | 50% | 500 |
| mw-drawer-close | tasks/frontier/mw-drawer-close_24.py | 24 | 100% | 500 |
| mw-drawer-open | tasks/frontier/mw-drawer-open_32.py | 32 | 47.8% | 500 |
| mw-peg-insert-side | tasks/frontier/mw-peg-insert-side_59.py | 59 | 76.6% | 500 |
| mw-peg-insert-side | tasks/frontier/mw-peg-insert-side_65.py | 65 | 98.2% | 500 |
| pusht | tasks/frontier/pusht_244.py | 244 | 54.6% | 500 |
| pusht | tasks/frontier/pusht_256.py | 256 | 92.6% | 500 |
| pusht | tasks/frontier/pusht_353.py | 353 | 99.8% | 500 |
| pusht-pixels | tasks/frontier/pusht-pixels_353.py | 353 | 96.4% | 500 |
| hand-rotz | tasks/frontier/hand-rotz_24.py | 24 | 1% | 500 |
| hand-rotz | tasks/frontier/hand-rotz_33.py | 33 | 2.6% | 500 |
| hand-rotz | tasks/frontier/hand-rotz_58.py | 58 | 8.8% | 500 |
| hand-rotz | tasks/frontier/hand-rotz_174.py | 174 | 40.4% | 500 |
| hand-rotz | tasks/frontier/hand-rotz_265.py | 265 | 45.8% | 500 |
