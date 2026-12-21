# CHANGELOG


## v4.2.1 (2026-12-21)

### Bug Fixes

- **dock_area**: Keep the cards 8 px inside the canvas
  ([`6d4d7a9`](https://github.com/bec-project/bec_widgets/commit/6d4d7a9b12a8fe387873e3920c7f15868eeadf80))


## v4.2.0 (2026-12-18)

### Bug Fixes

- **ring_progress_bar**: Fold each ring's settings in a group box with mode and delete in its title
  ([`34be218`](https://github.com/bec-project/bec_widgets/commit/34be21800955733ca48655489bb95cc7875ed51f))

- **scan_control**: Tighten the spacing of the top rows and group boxes
  ([`7f4a4b0`](https://github.com/bec-project/bec_widgets/commit/7f4a4b0674a01f6f95bb52f08ab978d0b7032508))

- **tables**: Mark tables without a row header for the rounded header band
  ([`acbfdc7`](https://github.com/bec-project/bec_widgets/commit/acbfdc7e2895e042e48114d448c2225f4c810866))

### Continuous Integration

- **benchmark**: Compare base and head on the same runner
  ([`b9ef800`](https://github.com/bec-project/bec_widgets/commit/b9ef800cb240a79d48ae1f4859ead7add0190d8d))

### Features

- **curve_tree**: Editors fill their cells as a grid
  ([`ed5aea9`](https://github.com/bec-project/bec_widgets/commit/ed5aea912a192251645a052a34d508e84008ab90))

- **scan_control**: Foldable group boxes
  ([`8ccc824`](https://github.com/bec-project/bec_widgets/commit/8ccc824083117c5122654f4d9c0924d5d5002530))


## v4.1.0 (2026-12-17)

### Bug Fixes

- **button_focus**: Let splitter handles react to hover with the macOS style
  ([`4f19418`](https://github.com/bec-project/bec_widgets/commit/4f1941810bdae894650bebf3aaaa889949078c32))

- **button_focus**: Round tooltips on macOS and bring them closer to the cursor
  ([`e86fec0`](https://github.com/bec-project/bec_widgets/commit/e86fec090491f3a0dceb4eb5737891b69c978b8e))

- **combobox**: Give completer popups the rounded corners and single edge of other popups
  ([`e301177`](https://github.com/bec-project/bec_widgets/commit/e3011774e9f8a0f09ecf42e99368e1ad57f59697))

- **curve_settings**: Line up the x axis labels with their fields
  ([`7a4b072`](https://github.com/bec-project/bec_widgets/commit/7a4b0727304f9b3b941b132366b4859468fdc526))

- **dock_area**: Keep dock contents inside the frame of their card
  ([`0c9c1e6`](https://github.com/bec-project/bec_widgets/commit/0c9c1e6565c870bbaba163b0cb2e22b6b827e8dd))

- **dock_area**: Keep theme styling after switching between light and dark
  ([`ac1694e`](https://github.com/bec-project/bec_widgets/commit/ac1694e83e0b2d7a4565afc538f7be97df9ccdf1))

- **toggle**: Make the track of a switched-off toggle visible in group boxes
  ([`cf278c4`](https://github.com/bec-project/bec_widgets/commit/cf278c4790e9f582254049087726b6f1f903b19b))

### Features

- **theme**: Give the side panel and the dock area toolbars the frame colours of the theme
  ([`7891787`](https://github.com/bec-project/bec_widgets/commit/789178739d8c700c255e97a42a7e5514fa9f06c4))


## v4.0.4 (2026-12-17)

### Bug Fixes

- Let icons follow the theme on their own
  ([`5866eb6`](https://github.com/bec-project/bec_widgets/commit/5866eb6bf8f5491f94290d36bd2676c95c45da1f))

- **position_indicator**: Start the demo with apply_theme
  ([`1a9a754`](https://github.com/bec-project/bec_widgets/commit/1a9a754a421fc4fa045aed7dadbcb024d37c5025))

### Refactoring

- Import material icons from bec_material_icons
  ([`03bf4b6`](https://github.com/bec-project/bec_widgets/commit/03bf4b6d05ee667a7e6c221e7943dfcd111df615))

- Import Theme and AccentColors from the public bec_qthemes API
  ([`b8e666c`](https://github.com/bec-project/bec_widgets/commit/b8e666c75fb8ce21d811e3e11514a3aee22a84cb))

- **colors**: Remove get_theme_palette
  ([`1dabadc`](https://github.com/bec-project/bec_widgets/commit/1dabadc052cc106c7994bca07571fbedca9f5592))


## v4.0.3 (2026-12-16)

### Bug Fixes

- Paint the limit track and the idle spinner ring with the theme track colour
  ([`72aa559`](https://github.com/bec-project/bec_widgets/commit/72aa559da6619e8b3aa8b329dd0af2b1e27f0fdc))

- **beamline_state_manager**: Drop the side padding around state rows
  ([`79fc511`](https://github.com/bec-project/bec_widgets/commit/79fc5113e6eefd1fe337a9a453842f5b1ac8ad41))

- **positioner_box**: Grow the fixed device box to fit its content
  ([`52bb45b`](https://github.com/bec-project/bec_widgets/commit/52bb45b4124e4a78288acf3480f80a5ccfc2c51d))


## v4.0.2 (2026-12-15)

### Bug Fixes

- **tests**: Give each test its own fake redis and a 10 ms listener poll
  ([`faa8555`](https://github.com/bec-project/bec_widgets/commit/faa8555cca47cd533fec1a4f14cfb44498336463))


## v4.0.1 (2026-12-15)

### Bug Fixes

- **bec_status_box**: Tint a hovered service row so the hover shows on a card
  ([`b7361ea`](https://github.com/bec-project/bec_widgets/commit/b7361eaa8601b67cf8feb480a3550f30e2276621))

### Build System

- Replace black and isort with ruff
  ([`69f0769`](https://github.com/bec-project/bec_widgets/commit/69f0769f668ef826181da9cfa1e7be414913eca6))

### Refactoring

- **waveform**: Remove pandas output from get_all_data
  ([`87eb01e`](https://github.com/bec-project/bec_widgets/commit/87eb01e429606d8649ec0b0e3f2180291215546b))


## v4.0.0 (2026-12-04)

### Features

- **plots**: Add update rate, warnings and scan following to PlotBase
  ([`78a1200`](https://github.com/bec-project/bec_widgets/commit/78a1200195638a8b58edd61d055f0ca79f570905))

- **waveform**: Consume the DataAPI and load large curves by view
  ([`cb8d8f0`](https://github.com/bec-project/bec_widgets/commit/cb8d8f0a22e031c28cfccb477c7007667aee2e8f))

- **widgets**: Add the QtDataSubscription bridge for the DataAPI
  ([`2e5320f`](https://github.com/bec-project/bec_widgets/commit/2e5320f9f87e309d5764db9035ef0c6a2dcdd994))

### Refactoring

- **heatmap**: Consume the DataAPI for live and history
  ([`0b09b7d`](https://github.com/bec-project/bec_widgets/commit/0b09b7d28d7fd2d0d63ff6a7f396e4c80a047dac))

- **image**: Consume the DataAPI for async and preview streams
  ([`74f85a1`](https://github.com/bec-project/bec_widgets/commit/74f85a13e807f094331f3ab5fcdc2832dd1f2e1f))

- **motor_map**: Pair positions through continuous correlation
  ([`774cdac`](https://github.com/bec-project/bec_widgets/commit/774cdac21a84af48c11525ecf0f50a776ad9c90a))

- **multi_waveform**: Select device and signal through the DataAPI
  ([`b020653`](https://github.com/bec-project/bec_widgets/commit/b02065367d5418370377bf5e30e1a2f3f67c1446))

- **scatter_waveform**: Consume the DataAPI for live and history
  ([`f4b0e7b`](https://github.com/bec-project/bec_widgets/commit/f4b0e7b6c922561a776d34f12930e9818ecd4a79))

- **widgets**: Read device values through the DataAPI
  ([`9f5ec5d`](https://github.com/bec-project/bec_widgets/commit/9f5ec5d67693048e7ebe0394fc8ef7de6879ee37))

### Testing

- **bench**: Add a DataAPI widget throughput benchmark
  ([`14a9d06`](https://github.com/bec-project/bec_widgets/commit/14a9d06f60bcab00a84e8dd6a5990ad1de9bd526))


## v3.45.4 (2026-12-04)

### Bug Fixes

- **theme_utils**: Apply the pixel ratio once to crisp icons
  ([`e0a4d1d`](https://github.com/bec-project/bec_widgets/commit/e0a4d1d8267f4aebe347e6e1e10caa014f0a0b8f))


## v3.45.3 (2026-12-03)

### Bug Fixes

- **bec_queue**: Show scans from other queues in the finished list
  ([`326034c`](https://github.com/bec-project/bec_widgets/commit/326034ca8747acccf79d0106672344f675d3fcb9))

### Build System

- Require qtmonaco 0.12.1 so pylsp stops with the app
  ([`cd7fd65`](https://github.com/bec-project/bec_widgets/commit/cd7fd65e51dcf784bd3a7c61b2c45e5712543941))


## v3.45.2 (2026-11-25)

### Bug Fixes

- **button_focus**: Space and enter no longer press buttons
  ([`b3b3615`](https://github.com/bec-project/bec_widgets/commit/b3b3615dcbe93b6a2044235ae3a38682d41add8a))

- **scan_control**: Restore confirms a typed scan name like start
  ([`850a6d5`](https://github.com/bec-project/bec_widgets/commit/850a6d57f603982737cc772b5746ea96a4816474))


## v3.45.1 (2026-11-24)

### Bug Fixes

- **main_app**: Switch views by their registered ids so the startup view is checked
  ([`be557f2`](https://github.com/bec-project/bec_widgets/commit/be557f2c39977459c2a036b52b3f846f5b139d34))


## v3.45.0 (2026-11-24)

### Features

- **scan_status_item**: Double-click on the scan pill docks the scan queue
  ([`2661cdc`](https://github.com/bec-project/bec_widgets/commit/2661cdca3ff32e9aaaacdfc3dd2bf5505db424a5))

- **status_pill**: Open status bar pill cards on click instead of hover
  ([`ed679df`](https://github.com/bec-project/bec_widgets/commit/ed679df799f5d48168895afee0785c9fbb6bfe45))


## v3.44.1 (2026-11-17)

### Bug Fixes

- **entry_validator**: Name validate_signal parameters device and signal
  ([`08ab594`](https://github.com/bec-project/bec_widgets/commit/08ab59440da6bafa951f1d9a3a7a107388745c08))

- **image**: Frame renders no longer disable colorbar autorange
  ([`9237212`](https://github.com/bec-project/bec_widgets/commit/92372122e2d317c168777b1a5d1b740268f0ae79))

- **signal_combobox**: Resolve the signal config from the displayed text
  ([`4288bc6`](https://github.com/bec-project/bec_widgets/commit/4288bc661bf0e0f9cebabd319514b29113229292))

### Continuous Integration

- Add PR line count workflow
  ([`590bf92`](https://github.com/bec-project/bec_widgets/commit/590bf92b9728d12ff0ecd6a0b0d79f473d789ba9))

### Performance Improvements

- **waveform**: Hide curve symbols above 1000 points
  ([`9e0cfc8`](https://github.com/bec-project/bec_widgets/commit/9e0cfc851802f6a747c9e17d0449972da26928e7))


## v3.44.0 (2026-11-12)

### Bug Fixes

- **waveform**: Cap accumulated scan overlays at 50
  ([`a3f5a15`](https://github.com/bec-project/bec_widgets/commit/a3f5a15b7a5c484dc44f4e68e3ea44d9c008516e))

### Features

- **waveform**: Overlay successive scans
  ([`956c8ff`](https://github.com/bec-project/bec_widgets/commit/956c8ff043f04c2e15d8465062907de344572ca0))


## v3.43.0 (2026-11-09)

### Bug Fixes

- **bec_status_box**: Detect restarted services by process start change
  ([`4ce1195`](https://github.com/bec-project/bec_widgets/commit/4ce119560fd5c38e04b7f8ad56bb0ce6dbc0220d))

### Features

- **bec_status_box**: Show grouped service rows with details and a server restart
  ([`277f15f`](https://github.com/bec-project/bec_widgets/commit/277f15fb5d95b9bfb258f81a94d143c8b1a85b49))

- **main_window**: Add a BEC server pill with the status box on hover to the status bar
  ([`23e5f5f`](https://github.com/bec-project/bec_widgets/commit/23e5f5f3f9df82974710f72483d4250f85330812))

- **main_window**: Add a compact icon style for status bar pills
  ([`559565e`](https://github.com/bec-project/bec_widgets/commit/559565e4a1c73b9d686a991f9d8001915857e0f5))

### Refactoring

- **bec_status_box**: Convert service info without changing the status messages
  ([`0889add`](https://github.com/bec-project/bec_widgets/commit/0889addc25d7324742ebef8b3ac16c3b5b08c6fb))


## v3.42.0 (2026-11-09)

### Features

- **bec_queue**: Replace the scan queue with a list and detail view
  ([`63bb68d`](https://github.com/bec-project/bec_widgets/commit/63bb68dbce5e8b266f9ce3e058bd4b11749c12d3))

- **main_window**: Add generic status bar pills with an interactive hover card
  ([`8615cd0`](https://github.com/bec-project/bec_widgets/commit/8615cd037c8a635b790ee34d2017d8b0f16530e3))

- **positioner_box**: Use the stop button as a plain device stop in all positioner boxes
  ([`9a01751`](https://github.com/bec-project/bec_widgets/commit/9a01751246b8fbb970a1918b09fa6db6310bc5d7))

- **scan_progressbar**: Replace the scan progress bar with live scan hook steps, also in the status
  bar
  ([`ad99f80`](https://github.com/bec-project/bec_widgets/commit/ad99f801ee0ef0c9cac3ebfa43d8adb8bd779a95))

- **stop_button**: Add finish-scan option and new look to the stop button
  ([`c35539f`](https://github.com/bec-project/bec_widgets/commit/c35539f7791c74ce33eecd79c51a333ece43deef))

### Refactoring

- **hover_widget**: Replace WidgetTooltip with the shared hover card
  ([`d918df7`](https://github.com/bec-project/bec_widgets/commit/d918df79d91df459f0e7436580e8caf4c173c3b5))

- **queue**: Separate RPC method names from arguments
  ([`c410f13`](https://github.com/bec-project/bec_widgets/commit/c410f134688aade5ed799f0d8ff62ada086b68a7))


## v3.41.1 (2026-11-09)

### Bug Fixes

- Strip the embedded color profile from BEC app icons
  ([`d984ba9`](https://github.com/bec-project/bec_widgets/commit/d984ba91a9654bff33278450666c93119b1b1f3e))

### Refactoring

- **busy_loader**: Share BusyStateWidget and build CustomBusyWidget on it
  ([`ea468d7`](https://github.com/bec-project/bec_widgets/commit/ea468d79df7b23fb53457cbcecb3f3fc493f1c69))

- **round_frame**: Replace RoundedFrame with theme-styled QFrame
  ([`4afaf20`](https://github.com/bec-project/bec_widgets/commit/4afaf20e34c52f2f31fdc46b9ff2d09a8e2d6ba1))

### Testing

- **device_manager**: Check the busy progress card follows the theme
  ([`f1c7887`](https://github.com/bec-project/bec_widgets/commit/f1c78875e0b1a5d40b25fada3889d5ae196bd4f5))


## v3.41.0 (2026-10-21)

### Features

- Close main app on server client restart requests
  ([`10e203f`](https://github.com/bec-project/bec_widgets/commit/10e203f311c32f8e1143a87ad9d1a173e2cbc916))


## v3.40.6 (2026-10-20)

### Bug Fixes

- **scan_metadata**: Leave required numbers and yes/no fields empty until filled in
  ([`04a6488`](https://github.com/bec-project/bec_widgets/commit/04a6488099e1a95f3e99546dfad8ef1ceb9d0186))

### Refactoring

- **colormap_selector**: Remove ColormapSelector in favour of BECColorMapWidget
  ([`fdf1d77`](https://github.com/bec-project/bec_widgets/commit/fdf1d77c54bee99b1fba147c788804fbb68f2ce6))

- **device_browser**: Remove the DeviceBrowser widget
  ([`6ebaee8`](https://github.com/bec-project/bec_widgets/commit/6ebaee8648838f9087a62cf756042bb7c628d649))

- **device_manager**: Remove unused available device resources package
  ([`6692c7e`](https://github.com/bec-project/bec_widgets/commit/6692c7e547bf4b9e231059a9b7fddadd5b0aa91f))

- **forms**: Remove the old TypedForm and PydanticModelForm stack
  ([`480637f`](https://github.com/bec-project/bec_widgets/commit/480637f7cd0bb46c1d1594eadd165b818aae7ab5))

- **scan_metadata**: Build the scan metadata form on PydanticWidgetForm
  ([`ca63c61`](https://github.com/bec-project/bec_widgets/commit/ca63c614a6223743b2c689a43c61e2abfce57570))


## v3.40.5 (2026-10-17)

### Bug Fixes

- **pdf_viewer**: Connect document status once instead of disconnecting unconnected slots
  ([`af2c748`](https://github.com/bec-project/bec_widgets/commit/af2c748127be6b3ed45d3c1c7c8f32008e98507c))

- **signal_proxy**: Make cleanup_signal_proxy idempotent
  ([`4c4e5fe`](https://github.com/bec-project/bec_widgets/commit/4c4e5febd80e1ea54baf09dc42a9463fd541f73b))

### Continuous Integration

- Bump GitHub actions to their Node 24 releases
  ([`0dd2f94`](https://github.com/bec-project/bec_widgets/commit/0dd2f944cdd4fc2828ce84fb4e993838d4f43da2))

### Testing

- Remove collection and deprecation warnings from unit tests
  ([`16765e5`](https://github.com/bec-project/bec_widgets/commit/16765e5d68325b0be63c510cb4a7d664e4f402e5))


## v3.40.4 (2026-10-16)

### Bug Fixes

- **device_manager**: Compare SortTableItem by text when it has no sort data
  ([`68d5093`](https://github.com/bec-project/bec_widgets/commit/68d5093002364ce4d9120263cfa029afa773eb25))

### Continuous Integration

- Keep faulthandler enabled after pytest exits
  ([`83eb874`](https://github.com/bec-project/bec_widgets/commit/83eb8748ae46e12b628fae8660395472aba1262a))

### Refactoring

- **client_utils**: Remove unused WidgetNameSpace
  ([`5a4b328`](https://github.com/bec-project/bec_widgets/commit/5a4b3283181b165c69d4f4acd934615155ec6144))

- **color_button**: Merge ColorButton into ColorButtonNative
  ([`824979f`](https://github.com/bec-project/bec_widgets/commit/824979f7c4d8409ecfcd7cd94fa29ecd61fcde4c))

- **device_browser**: Remove unused PresetClassDeviceConfigDialog
  ([`1a790c2`](https://github.com/bec-project/bec_widgets/commit/1a790c296442f6173440208f23dbe273cbbe89e2))

- **device_manager**: Share one SortTableItem with an optional sort key
  ([`9c8800a`](https://github.com/bec-project/bec_widgets/commit/9c8800a8fa8215832d3c094ec07b5091b7154ec9))

- **examples**: Remove the TicTacToe Designer plugin example
  ([`74daa7f`](https://github.com/bec-project/bec_widgets/commit/74daa7fdcbf29ed0a8fa612aedcd250513a74f22))

- **multi_waveform**: Remove unused MultiWaveformSelectionToolbarBundle
  ([`ebe6707`](https://github.com/bec-project/bec_widgets/commit/ebe67079f38ee18e671e7fc0528ac0381f66d291))

- **rpc**: Remove unused rpc_public and register_rpc_methods decorators
  ([`f606fa8`](https://github.com/bec-project/bec_widgets/commit/f606fa8a713156e08734455e8aebe595ccef4d18))

- **toolbar**: Remove unused TutorialAction
  ([`4d6a07a`](https://github.com/bec-project/bec_widgets/commit/4d6a07a940edddc055656cf7b67ac47144dfa6dc))

- **utils**: Remove unused GridLayoutManager
  ([`a857c96`](https://github.com/bec-project/bec_widgets/commit/a857c966164ca8b35d5731cde3acc4c89a5e2ae3))

- **utils**: Remove unused QtRedisMessageWaiter
  ([`9cce9df`](https://github.com/bec-project/bec_widgets/commit/9cce9dfe465942c487469d36e77ac2137c90d493))

- **utils**: Remove unused ThreadTracker
  ([`1efd0cf`](https://github.com/bec-project/bec_widgets/commit/1efd0cf4b886b16282099f91e387ee9719de1939))

- **utils**: Remove unused widget image reference helpers
  ([`bfd8235`](https://github.com/bec-project/bec_widgets/commit/bfd82350cd597e707007949cf3683ada5cf9379d))


## v3.40.3 (2026-10-16)

### Bug Fixes

- **dock_area**: Bind deferred splitter callbacks and stop busy polling
  ([`7ce6bf2`](https://github.com/bec-project/bec_widgets/commit/7ce6bf2a5ab07a566d46e97e8199974f5b667633))

- **dock_area**: Skip superseded deferred layout ratio requests
  ([`4cfb49f`](https://github.com/bec-project/bec_widgets/commit/4cfb49ff9538415530cd12377650c4957b097769))


## v3.40.2 (2026-10-15)

### Bug Fixes

- **bec_queue**: Remove the clicked row on abort
  ([`0f325a7`](https://github.com/bec-project/bec_widgets/commit/0f325a75490350e038c3a8fd64c113b76c11f704))

### Refactoring

- **assets**: Remove unused alignment_1d icon
  ([`4120f27`](https://github.com/bec-project/bec_widgets/commit/4120f270075ce7a68ac7a1b1255be815b91cea96))

- **utils**: Remove unused BECTable
  ([`e4b6589`](https://github.com/bec-project/bec_widgets/commit/e4b6589c4dd71022eec7fe9852f4f69d498a43bf))

- **utils**: Remove unused DoubleValidationDelegate
  ([`49643b8`](https://github.com/bec-project/bec_widgets/commit/49643b8374fac76398e7b082ca0423e9116177f6))


## v3.40.1 (2026-10-15)

### Bug Fixes

- **ophyd_validation**: Shut down the validation thread pool on cleanup
  ([`592323c`](https://github.com/bec-project/bec_widgets/commit/592323c5756122acac218f5c348feea1d7ed1f3e))


## v3.40.0 (2026-10-15)

### Bug Fixes

- **widgets**: Remove CompactPopupWidget and all its usage
  ([`c9a836f`](https://github.com/bec-project/bec_widgets/commit/c9a836f85098ea5ccdb35fc5189543cf79484daa))

### Chores

- Drop scan base-class filter and require BEC 4.0
  ([`703513b`](https://github.com/bec-project/bec_widgets/commit/703513b1759a3832d87aa4a83ff704592104dbf7))

### Features

- **forms**: Show metadata validation errors under each field
  ([`1a710e5`](https://github.com/bec-project/bec_widgets/commit/1a710e5a9c1e243cca44e9bc25a3339d96fc05d9))


## v3.39.5 (2026-10-09)

### Bug Fixes

- **dict_backed_table**: Check only keys on edit and connect autoscale once
  ([`72255b9`](https://github.com/bec-project/bec_widgets/commit/72255b90b03536fbacd421e6ca0cfbab904faeb3))

- **dict_backed_table**: Follow the Qt item model update rules
  ([`bf793fb`](https://github.com/bec-project/bec_widgets/commit/bf793fb72dbf8426e3b26b3ca34c884177bd04bb))


## v3.39.4 (2026-10-09)

### Bug Fixes

- **curve_settings**: Edit curve copies and drop removed curves
  ([`00f7f56`](https://github.com/bec-project/bec_widgets/commit/00f7f566b2b407e02fbcb91dc068ad3feb4a2a36))

- **curve_settings**: Keep custom curves and DAP settings on apply
  ([`6a37b36`](https://github.com/bec-project/bec_widgets/commit/6a37b36ede882d2484c97c953f5ecc63d99a47f0))


## v3.39.3 (2026-10-07)

### Bug Fixes

- **bec_widget**: Release cell widgets from item views on cleanup
  ([`edac5c2`](https://github.com/bec-project/bec_widgets/commit/edac5c262ce7f8400e0cd5eb2f60bce9454cb944))


## v3.39.2 (2026-10-07)

### Bug Fixes

- **bec_console**: Clear the console registry when the application quits
  ([`07614a0`](https://github.com/bec-project/bec_widgets/commit/07614a0bbe51b1af83bce316c2d22e7de25567c9))


## v3.39.1 (2026-10-07)

### Bug Fixes

- **plots**: Drop deferred timers of closed plot widgets
  ([`a1f3730`](https://github.com/bec-project/bec_widgets/commit/a1f3730c60650ad5b9dc76f979adca0578bbd3f3))

- **plots**: Stop signal proxies after cleanup
  ([`9296575`](https://github.com/bec-project/bec_widgets/commit/929657538ab98e9339425201948316e210ef7e20))

- **widgets**: Skip deferred single shots of closed widgets
  ([`87b33bc`](https://github.com/bec-project/bec_widgets/commit/87b33bc35574ae2bcc5230d178757ca0a14277de))

- **widgets**: Stop queued delivery timers of signal proxies on cleanup
  ([`63d1369`](https://github.com/bec-project/bec_widgets/commit/63d136917e0d11389d8492ba27462c15aae6a664))

### Refactoring

- **widgets**: Move _call_later from PlotBase to BECWidget
  ([`fd8707d`](https://github.com/bec-project/bec_widgets/commit/fd8707d7f56f02a0321f6d454ba7ebd6251a8644))


## v3.39.0 (2026-10-07)

### Bug Fixes

- **dispatcher**: Select the wrapper subscribed to the requested topic on disconnect
  ([`ff4c3ac`](https://github.com/bec-project/bec_widgets/commit/ff4c3acbef4be46418ce9ec272ba977009e97dee))

### Features

- **dispatcher**: Optional topics in disconnect_slot and release across all matching wrappers
  ([`65776d5`](https://github.com/bec-project/bec_widgets/commit/65776d5627a5464439441f9f16957165c0d87e93))

### Testing

- **dispatcher**: Cancel queued deliveries when disconnect_slot releases several wrappers
  ([`5c91eb0`](https://github.com/bec-project/bec_widgets/commit/5c91eb03a7f5b5c2c45f4ab65d9dab5673ec6079))


## v3.38.1 (2026-10-07)

### Bug Fixes

- **designer**: Release pyqtgraph theme callbacks before shutdown
  ([`ed145cc`](https://github.com/bec-project/bec_widgets/commit/ed145cc6d69d586901bcc4659cea444b32e7a081))

- **theme**: Invalidate widget theme connections during cleanup
  ([`a03f868`](https://github.com/bec-project/bec_widgets/commit/a03f868af7e0788ebb4ac21a4c92c4e8b631f891))


## v3.38.0 (2026-10-06)

### Bug Fixes

- **tests**: Client_mocks moved inside the package, imports for tests adjusted
  ([`d4eb7cb`](https://github.com/bec-project/bec_widgets/commit/d4eb7cbb51a400a763e26313ab3918712a4801ad))

### Features

- **tests**: Ship widget test fixtures importable by plugin repositories
  ([`7262291`](https://github.com/bec-project/bec_widgets/commit/7262291818fdfff32a99a1e14eae142db56707f6))

### Refactoring

- **tests**: Utils changed to fake_devices
  ([`4ae5514`](https://github.com/bec-project/bec_widgets/commit/4ae55143a3611389cb20bb053fb7c1fe280ee121))


## v3.37.5 (2026-10-06)

### Bug Fixes

- **notifications**: Bound broker replay store, hide broker from RPC, survive reset
  ([`e508cdd`](https://github.com/bec-project/bec_widgets/commit/e508cdd5d2577789aeabe8ecfc333009f19cb8ba))

- **notifications**: Keep BECNotificationBroker singleton alive app-wide and prune expired replay
  entries
  ([`b57c72f`](https://github.com/bec-project/bec_widgets/commit/b57c72f5ebed859fc0de7d5ee53f52119b46244c))

- **notifications**: Keep open MAJOR alarms in the replay store and never recreate the broker on
  toast close
  ([`6f9c687`](https://github.com/bec-project/bec_widgets/commit/6f9c687c6fc94824b7c8d4a31c1f6c3c9611fa7b))

- **notifications**: Wire toast close broadcasting once in add_notification
  ([`1016240`](https://github.com/bec-project/bec_widgets/commit/10162409e0270eb905b4211e11c227500be7e8fc))

### Build System

- **deps**: Require bec_qthemes>=1.3.7
  ([`4dca9a3`](https://github.com/bec-project/bec_widgets/commit/4dca9a39089f47c7564ecf71847aff52e02da4ce))

### Testing

- **icons**: Guard against the material icon segfault in cyclic garbage
  ([`b61f57c`](https://github.com/bec-project/bec_widgets/commit/b61f57c2e0aab7350e4ea45aa2aa3b577a6264a0))

Runs the device manager's icon caches through cyclic garbage collection in a child process. It
  segfaults (SIGSEGV in the QIcon destructor) with bec_qthemes releases that lack the icon engine
  ownership fix, and passes once bec_widgets requires a fixed bec_qthemes.


## v3.37.4 (2026-10-05)

### Bug Fixes

- **dispatcher**: Add dispatcher relay
  ([`bd0a231`](https://github.com/bec-project/bec_widgets/commit/bd0a23186395b92c25d3dfd960099e55bd99c804))

- **dispatcher**: Remove sender verification from SafeSlot
  ([`efc65bd`](https://github.com/bec-project/bec_widgets/commit/efc65bdf07f60a5b0ccbdcc13e1ed8fc014c913b))

Keep receiver lifetime checks in dispatcher invalidation and relay delivery. Deliver subscription
  context through metadata so waveform async updates and log ingestion work without
  QObject.sender(). Reject stale scan updates.

Add regression coverage for queued delivery, subscription context isolation, and waveform and
  logpanel updates through the dispatcher relay.

### Build System

- **bec**: Allow v4 release
  ([`719b06b`](https://github.com/bec-project/bec_widgets/commit/719b06b8c77a539ec3b1b14ee01369085b507438))


## v3.37.3 (2026-10-01)

### Bug Fixes

- **positioner_box**: Move via scans.mv instead of deprecated Positioner.move
  ([`0487c5d`](https://github.com/bec-project/bec_widgets/commit/0487c5d3e232a150984917da56c434ff499dd3a0))

### Build System

- Bump pyside6_qtermwidget to 0.6.6.11.1 for python 3.14 support
  ([`3e9eea4`](https://github.com/bec-project/bec_widgets/commit/3e9eea4d2dfd9482163c54a6ca16b2d450379504))

- **deps**: Update isort requirement from <9.0,>=5.13 to >=5.13,<10.0
  ([`3025dd6`](https://github.com/bec-project/bec_widgets/commit/3025dd666d4dd7c0a632179b7bc8e80a1e0a92e2))

Updates the requirements on [isort](https://github.com/PyCQA/isort) to permit the latest version. -
  [Release notes](https://github.com/PyCQA/isort/releases) -
  [Changelog](https://github.com/PyCQA/isort/blob/main/CHANGELOG.md) -
  [Commits](https://github.com/PyCQA/isort/compare/5.13.0...9.0.1)

--- updated-dependencies: - dependency-name: isort dependency-version: 9.0.1

dependency-type: direct:production ...

Signed-off-by: dependabot[bot] <support@github.com>

- **deps**: Update python-slugify requirement from ~=8.0 to >=8,<10
  ([`86f550a`](https://github.com/bec-project/bec_widgets/commit/86f550aa4159faafd986f486cd142c30acc8c8ca))

Updates the requirements on [python-slugify](https://github.com/un33k/python-slugify) to permit the
  latest version. - [Release notes](https://github.com/un33k/python-slugify/releases) -
  [Changelog](https://github.com/un33k/python-slugify/blob/master/CHANGELOG.md) -
  [Commits](https://github.com/un33k/python-slugify/compare/v8.0.0...v9.0.0)

--- updated-dependencies: - dependency-name: python-slugify dependency-version: 9.0.0

dependency-type: direct:production ...

Signed-off-by: dependabot[bot] <support@github.com>

### Continuous Integration

- Add Python 3.14 to the test matrix
  ([`6292bd9`](https://github.com/bec-project/bec_widgets/commit/6292bd91d4b19204e0f0acdfdeb779a00052fe68))

### Documentation

- Add python 3.14 to the readme badge
  ([`4be2271`](https://github.com/bec-project/bec_widgets/commit/4be2271f0ef230fb5e9842965fabc90323f5776d))

### Testing

- **e2e**: Drop legacy scans removed in bec v4 from expected scans
  ([`06dcc85`](https://github.com/bec-project/bec_widgets/commit/06dcc857003958bc597e6e9dd09e243120b80dc1))

- **e2e**: Plot SimWaveform AsyncSignal data in async plotting test
  ([`fcd3051`](https://github.com/bec-project/bec_widgets/commit/fcd30512fed6e36c68e4f774acd3a344136be9ee))


## v3.37.2 (2026-09-28)

### Bug Fixes

- **dependencies**: Update version constraints BEC
  ([`92f31f8`](https://github.com/bec-project/bec_widgets/commit/92f31f8a304d2f82af1a398738112632d6dfd8b1))


## v3.37.1 (2026-09-15)

### Bug Fixes

- **signal combobox**: Update devices from main thread
  ([`00c2fda`](https://github.com/bec-project/bec_widgets/commit/00c2fdaadbb6c28292c405c396391b72e32be5b8))


## v3.37.0 (2026-09-07)

### Bug Fixes

- Remove Add-prefix from MultiWaveform and ScatterWaveform
  ([`9d5da61`](https://github.com/bec-project/bec_widgets/commit/9d5da6137b000be05bd650e9688d81d928353631))

- **signal_info_label**: Various fixes to implementation of signal info in plotting widgets
  ([`870eb91`](https://github.com/bec-project/bec_widgets/commit/870eb910fac8bfd83db2a348373cf89ce857fe74))

### Features

- Generalized scan info label
  ([`bc5dca2`](https://github.com/bec-project/bec_widgets/commit/bc5dca29157972f01fa48a9b1368d5c88b624f6a))


## v3.36.0 (2026-08-25)

### Documentation

- Update .gitignore to include .python-version and AGENTS_PERSONAL.md
  ([`2655f30`](https://github.com/bec-project/bec_widgets/commit/2655f307c155bd9cb947e1f1bfac09c1b7de16f7))

- Update agents file
  ([`ddb6e6d`](https://github.com/bec-project/bec_widgets/commit/ddb6e6d1088e332f051ce7ac656d4d2f7abf13a1))

- Update AGENTS.md to clarify Qt module import rules and threading guidelines
  ([`9014417`](https://github.com/bec-project/bec_widgets/commit/9014417b84b1c6397369ef7ffe92043abe92b296))

### Features

- Add a startup stage profiler
  ([`a00b0c4`](https://github.com/bec-project/bec_widgets/commit/a00b0c40e30f8926f7ebdeb7c06f29525f49ec13))

- Report bytecode cache status to the launcher on startup
  ([`99349da`](https://github.com/bec-project/bec_widgets/commit/99349da3041080efa7aec9bcd5d567184b9920cd))

- Stream startup stages to the launcher over a progress socket
  ([`d6e523e`](https://github.com/bec-project/bec_widgets/commit/d6e523eea417231548ea2e1bebc8161364cf8cd3))

### Refactoring

- Remove redundant QTimer import in main_app
  ([`4c59064`](https://github.com/bec-project/bec_widgets/commit/4c59064d70a7d7bb7e3aac713a6463fdb784f33a))

### Testing

- Harden handshake tests against timing and stale socket files
  ([`ea222a0`](https://github.com/bec-project/bec_widgets/commit/ea222a06acef0284083a5c126c8bec6614b6711b))


## v3.35.0 (2026-08-24)

### Bug Fixes

- **toolbar**: Update plugin toolbar action titles to use pascal_to_title formatting
  ([`f7aed54`](https://github.com/bec-project/bec_widgets/commit/f7aed54433932c34fc2dc231eadfea48e70436be))

### Features

- **title**: Add pascal_to_title function and corresponding tests
  ([`c8e01a3`](https://github.com/bec-project/bec_widgets/commit/c8e01a38f406913bf2454d4239cb9596e73de54c))


## v3.34.0 (2026-08-17)

### Features

- **agents**: Curated AGENTS.md and CLAUDE.md files added with best practives for the project
  ([`84859d0`](https://github.com/bec-project/bec_widgets/commit/84859d044cd942640ae7cea4620678548637ab8b))


## v3.33.3 (2026-08-14)

### Bug Fixes

- **waveform**: Static dap curve updates not linked to scan id; optimization of custom curve fitting
  ([`dce6e30`](https://github.com/bec-project/bec_widgets/commit/dce6e306379cb31a1b63a443f8bf4c7fc58e0915))


## v3.33.2 (2026-08-12)

### Bug Fixes

- **scatter_waveform**: Trim live x/y/z buffers to common length before plotting
  ([`cab8844`](https://github.com/bec-project/bec_widgets/commit/cab8844d0dd3525344a9e599b474a86891dcd9e2))

### Performance Improvements

- **scatter**: Pooled quantized z-brushes enable symbol-atlas caching
  ([`dc57a90`](https://github.com/bec-project/bec_widgets/commit/dc57a90357c709c4ff57d31350b7c06d0fb9f7f0))


## v3.33.1 (2026-08-05)

### Bug Fixes

- **bec_signal_proxy**: Ensure argless emissions are replayed on unblock
  ([`0da3907`](https://github.com/bec-project/bec_widgets/commit/0da3907b1a15964353f67ca367bc4eafb9384c6e))


## v3.33.0 (2026-08-04)

### Bug Fixes

- **scan_control**: Switch the scan only once the typed name is confirmed
  ([`c07cd7c`](https://github.com/bec-project/bec_widgets/commit/c07cd7c47039ef1f5b32ac9d8ab3eb113a8d2675))

Co-Authored-By: Claude Opus 5 <noreply@anthropic.com>

### Features

- **scan_control**: Make the scan selection combobox editable
  ([`33ea484`](https://github.com/bec-project/bec_widgets/commit/33ea484da615b7aed33dd3b63cb67cbf3c841e0f))

Co-Authored-By: Claude Opus 5 <noreply@anthropic.com>


## v3.32.2 (2026-08-04)

### Bug Fixes

- **connector**: Break C++-anchored reference cycle retaining task owners
  ([`115b0cf`](https://github.com/bec-project/bec_widgets/commit/115b0cf07ae1c28f143171e610785da1421fc37f))

- **connector**: Connect on_failed callbacks before the worker starts
  ([`1ac2987`](https://github.com/bec-project/bec_widgets/commit/1ac298736f2a92aad16ebad326f0d477342eb714))

- **connector**: Isolate worker task exceptions and remove bare excepts
  ([`a55c543`](https://github.com/bec-project/bec_widgets/commit/a55c543e16e88fce9fc3800349fa84048ab99e3f))

- **scan_control**: Restore last scan parameters without blocking the GUI
  ([`ec64ed9`](https://github.com/bec-project/bec_widgets/commit/ec64ed9a44693ada9d3356e95a09eaf7852f424f))


## v3.32.1 (2026-08-04)

### Bug Fixes

- **scan_control**: Report the visible scans in the allowed_scans property
  ([`8ea811e`](https://github.com/bec-project/bec_widgets/commit/8ea811ebb23a8ff540d5468e47f6ce63426fa93a))


## v3.32.0 (2026-08-04)

### Bug Fixes

- **scan_control**: Preserve configured default scan and label filter button
  ([`f30ab7b`](https://github.com/bec-project/bec_widgets/commit/f30ab7b164213170591c00ddcae33a54befe8bd5))

### Features

- **scan_control**: Add scan filter and docstring info dialogs
  ([`e06232e`](https://github.com/bec-project/bec_widgets/commit/e06232ee2103af04c322a13ff35b69b4602dcf26))

- **scan_control**: Add select all and clear buttons to scan filter dialog
  ([`afd8c9c`](https://github.com/bec-project/bec_widgets/commit/afd8c9c07cc57c3539c078588858c0f51ba7e621))


## v3.31.0 (2026-08-04)

### Bug Fixes

- **log_panel**: 'qsortfilterproxymodel.invalidaterowsfilter()' deprication replaced with new
  reccomended qt pattern
  ([`b12fa6d`](https://github.com/bec-project/bec_widgets/commit/b12fa6d71559d9a3614acc280bc0a46afb4b6a3b))

- **logpanel**: Correct filter slot docstrings and emit outside the filter-change bracket
  ([`c7269f5`](https://github.com/bec-project/bec_widgets/commit/c7269f5dbaefe42830c4db69dbb1112b4b76531c))

- **logpanel**: Keep the log queue out of the RPC registry and tear it down with the last panel
  ([`2c74371`](https://github.com/bec-project/bec_widgets/commit/2c7437142c2e35586aeb56478e1d19f2769a397c))

- **logpanel**: Lay out the time range dialog properly and prefill the active range
  ([`270b482`](https://github.com/bec-project/bec_widgets/commit/270b4829bc568dc57d7072e9fc28060aecb5230f))

- **logpanel**: Tint the jump-to-bottom icon with the pill text color in both themes
  ([`0c1651f`](https://github.com/bec-project/bec_widgets/commit/0c1651f62e638f8f633c5300f825e1fed58a3d05))

### Continuous Integration

- Replace pytest-cov with coverage CLI
  ([`d57bf84`](https://github.com/bec-project/bec_widgets/commit/d57bf84d9e66424d5d46f1d976c6e2b553069e60))

### Features

- **logpanel**: Add a font_size property for scaling the log table text
  ([`16a178f`](https://github.com/bec-project/bec_widgets/commit/16a178f53922564e6364b9b3ccdc8837db35a875))

- **logpanel**: Redesign toolbar, filtering, detail pane, and tailing affordances
  ([`327b2fd`](https://github.com/bec-project/bec_widgets/commit/327b2fdd850d2ff021a05a652ed8535bab0c477e))

- **logpanel**: Replace the level threshold dropdown with a checkable include-list
  ([`532a885`](https://github.com/bec-project/bec_widgets/commit/532a8858cd4b741df5ecf2edb8acfca403ab89a8))

### Performance Improvements

- **logpanel**: Rework pipeline with incremental model updates and ingest-time record flattening
  ([`b895050`](https://github.com/bec-project/bec_widgets/commit/b8950509435e564e3260c620b93659315e254913))

### Testing

- **e2e**: Drop cont_line_scan from expected scan selection
  ([`3d451f2`](https://github.com/bec-project/bec_widgets/commit/3d451f20cd23249c5e561b0fbfea69e847f5c536))


## v3.30.2 (2026-07-29)

### Bug Fixes

- **connector**: Register the exit handler only when it is wired to aboutToQuit
  ([`9615626`](https://github.com/bec-project/bec_widgets/commit/961562616ed57b3325f8aa57ac9f2c8c4560243b))

- **shutdown**: Correct client/dispatcher teardown ordering and run cleanup on all close paths
  ([`6c9381f`](https://github.com/bec-project/bec_widgets/commit/6c9381fe6f25689e1ad359b08c7a8fcd134da361))


## v3.30.1 (2026-07-29)

### Bug Fixes

- **rpc**: Isolate broadcast callbacks and retry delivery after failures
  ([`e07409c`](https://github.com/bec-project/bec_widgets/commit/e07409ca1b33731e06aa70340404d0e2a31816f8))

- **rpc**: Release dispatcher slot and registry callback on server shutdown
  ([`dc9b849`](https://github.com/bec-project/bec_widgets/commit/dc9b8497e53473eab4ae60f7bfb832b56479d76e))

- **rpc**: Weak, deduplicated registry callbacks with owner-safe lifecycle
  ([`5fd300d`](https://github.com/bec-project/bec_widgets/commit/5fd300d4037cd0d4dda2b6a64187c167e65df54a))

### Performance Improvements

- **rpc**: Skip registry broadcasts when nothing changed
  ([`f29632b`](https://github.com/bec-project/bec_widgets/commit/f29632bfd626e2397738bac2ff54dc173ae637e1))

### Testing

- Adapt to simplified device info
  ([`72c0076`](https://github.com/bec-project/bec_widgets/commit/72c007611b0f6e52a3608db359effcff1c3016b8))


## v3.30.0 (2026-07-24)

### Bug Fixes

- **bec-dispatcher**: Add disconnect_owner method to manage widget slot disconnections
  ([`f477bb5`](https://github.com/bec-project/bec_widgets/commit/f477bb5838b5a67ed4a8fc3f97ac294019d03c68))

- **bec_widget**: Run cleanup from deleteLater override instead of intercepting DeferredDelete
  events
  ([`6269919`](https://github.com/bec-project/bec_widgets/commit/6269919d0610590700f4a7ed9b58affa5073ae76))

- **bec_widget**: Run cleanup on every destruction path, not only closeEvent
  ([`029166f`](https://github.com/bec-project/bec_widgets/commit/029166f96ae4ae419b65bbbd89fdc41bf7f74216))

- **dispatcher**: Hold bound-method callbacks weakly; anchor ownerless callables explicitly
  ([`7f14e78`](https://github.com/bec-project/bec_widgets/commit/7f14e786899cd2245aec5b86ec8c45352aed0a7d))

- **dispatcher**: Honor cb_info when disconnecting a multiply-registered slot
  ([`f5e0467`](https://github.com/bec-project/bec_widgets/commit/f5e04675bd233194fbd2b884b3947befe47e37b1))

- **dispatcher**: Release owner slots in bulk and match owners by identity
  ([`e6c38ca`](https://github.com/bec-project/bec_widgets/commit/e6c38ca462c4691b0f2c6f49ba6215c501f14e30))

### Build System

- Support PySide6 6.11.1, pyqtgraph 0.14 and PySide6-QtAds 5.0.0, remove force x11 on Linux
  ([`3ba078e`](https://github.com/bec-project/bec_widgets/commit/3ba078ea5b8cc52e7ff4c717651e9d9dba0bd615))

### Continuous Integration

- Fix OPHYD_DEVICES_PATH export typo
  ([`eafabd4`](https://github.com/bec-project/bec_widgets/commit/eafabd43c0d2afbe5d8833b995afe96446dfbb30))

- **qt_webengine**: Added QTWEBENGINE_CHROMIUM_FLAGS: "--disable-gpu" to prevent segfaults on ci
  machines
  ([`720c1d1`](https://github.com/bec-project/bec_widgets/commit/720c1d13c6307f8068fbeea3583a5a5abb431b7c))

### Features

- **dispatcher**: Sweep subscriptions of dead owners; self-heal on connect
  ([`a8d4406`](https://github.com/bec-project/bec_widgets/commit/a8d440655148ba25d1dc6003d675140991dc9203))

### Refactoring

- Replace deprecated bec_lib connector internals
  ([`70a32de`](https://github.com/bec-project/bec_widgets/commit/70a32dee4fca6fd22b320761964ce1a67e6207d6))

- **widgets**: Drop teardown dispatcher disconnects now handled by disconnect_owner
  ([`01c922e`](https://github.com/bec-project/bec_widgets/commit/01c922eb802dee25db86f86e54cb9ae41fe518ac))

### Testing

- Start mocked client with no current scan to prevent mock leakage into scan_item
  ([`3c6b82d`](https://github.com/bec-project/bec_widgets/commit/3c6b82dceb8757c3abac54b9eaff87efa8d9562d))

- **lifecycle**: Cover all destruction paths, owner-bound lambdas, and the dead-slot sweep
  ([`b7d2194`](https://github.com/bec-project/bec_widgets/commit/b7d21944884acc4304fd9bac6aa8b69cf44ab853))

- **spinner**: Remove snap_and_compare tests
  ([`dc69265`](https://github.com/bec-project/bec_widgets/commit/dc69265a69ca9d304ad827c1fadfe00b4f287cdf))


## v3.29.8 (2026-07-23)

### Bug Fixes

- **dock_area**: Fix hiding title window for the first dock after second is added, countering the
  logic of QtADS DockContainerWidgetPrivate::addDockAreasToList code
  ([`a6e66a9`](https://github.com/bec-project/bec_widgets/commit/a6e66a902b47ced46b38a9b0ccf9e96700375fd4))


## v3.29.7 (2026-07-22)

### Bug Fixes

- **qt**: Correct SafeConnect double execution, stale connections, and SafeSlot override leakage
  ([`775aedc`](https://github.com/bec-project/bec_widgets/commit/775aedc2abff605d78fdb1655337becd7f44cd92))


## v3.29.6 (2026-07-22)

### Bug Fixes

- **widgets**: Remove theme_update kwarg; every BECWidget follows theme changes
  ([`3fb3588`](https://github.com/bec-project/bec_widgets/commit/3fb35882bb0879291f10937e1abfb19a62360f63))

### Refactoring

- Remove 'Add' prefix from toolbar action labels
  ([`1786dfc`](https://github.com/bec-project/bec_widgets/commit/1786dfc22b654e80135a7f6e4f6e1b767038545c))

- **forms**: Rename pretty-display theme hookup to stop shadowing BECWidget method
  ([`67007f7`](https://github.com/bec-project/bec_widgets/commit/67007f7e579c1df28b2b637e48f4e94041eef30c))


## v3.29.5 (2026-07-16)

### Bug Fixes

- Skip plugin manager tests
  ([`02628d9`](https://github.com/bec-project/bec_widgets/commit/02628d9aedbea1ff268012192618d6ab6f7c82c3))

- **crosshair**: Fix crosshair label for rgb
  ([`99f6e0b`](https://github.com/bec-project/bec_widgets/commit/99f6e0b3dc22a2d39ede4d908a7ea20bef996546))

- **image**: Fix crosshair intensity and roi slices for rgb image inputs
  ([`a87e768`](https://github.com/bec-project/bec_widgets/commit/a87e768b65bf32d82db24142398b95e3757b9ee7))

- **plot-base**: If image is rgb, skip update label intensity
  ([`7ee8955`](https://github.com/bec-project/bec_widgets/commit/7ee895560d2f486d3089cc90f3d549611a09a299))

### Refactoring

- Wait for crosshair to be visible
  ([`ffca33a`](https://github.com/bec-project/bec_widgets/commit/ffca33ad8203654a51925032c0c895d84176edcd))


## v3.29.4 (2026-07-16)

### Bug Fixes

- **image**: Custom colorbar histogram with a custom right-click menu for better UX
  ([`b776499`](https://github.com/bec-project/bec_widgets/commit/b77649954fe27e0014b28d5a1ab769e1884b7158))

- **plot_base**: Preserve fractional values when setting ranges from tuples
  ([`170a9c0`](https://github.com/bec-project/bec_widgets/commit/170a9c0b1d6ed18417cfa42552e3d916d32189ce))


## v3.29.3 (2026-07-14)

### Bug Fixes

- Replace custom tree with builtin filebrowser
  ([`cfa38e5`](https://github.com/bec-project/bec_widgets/commit/cfa38e549fb3cc24a04096bef23bc479bd74c48d))

- **ide-explorer**: Add tooltips for scripts and macros sections with help popups
  ([`e4159b9`](https://github.com/bec-project/bec_widgets/commit/e4159b97871870b863fcf3fe21bfc12bae925390))

- **ide-explorer**: Enhance file selection behavior across scripts and macros
  ([`70b8022`](https://github.com/bec-project/bec_widgets/commit/70b8022648b776792910902f6c8db115649aedb1))


## v3.29.2 (2026-07-14)

### Bug Fixes

- **image**: Guard layer access during/after teardown
  ([`9c6fa74`](https://github.com/bec-project/bec_widgets/commit/9c6fa74f656957166f38eabbb3ac4f4caafcfff2))

- **image**: Guard shape/dtype edge cases in the data path
  ([`c1ea65f`](https://github.com/bec-project/bec_widgets/commit/c1ea65f7f958a95d51051fead6f7f33894f18307))

- **image**: Prevent log-scale crash from non-finite color levels
  ([`aca13fb`](https://github.com/bec-project/bec_widgets/commit/aca13fb305e73c4138581c15a6d728aecd471197))


## v3.29.1 (2026-07-13)

### Bug Fixes

- **RPCServer**: Increase message expiration time from 60 to 3600 seconds
  ([`5de1afa`](https://github.com/bec-project/bec_widgets/commit/5de1afa292d6291cd41441d184680b79f63d9ff0))

### Refactoring

- **BECGuiClient**: Remove unused import of register_serializer_extension
  ([`cb6a7c5`](https://github.com/bec-project/bec_widgets/commit/cb6a7c5ab27ee572923fe12b9b09f936650a18bc))

- **BECGuiClient**: Streamline GUI server connection handling by removing redundant stream
  registration
  ([`b0e71aa`](https://github.com/bec-project/bec_widgets/commit/b0e71aac7785a9d7bc8d62e8eb15a75e1d05107f))


## v3.29.0 (2026-07-10)

### Features

- **heatmap**: Scan history plotting via browser popup and settings scan selection
  ([`53b2172`](https://github.com/bec-project/bec_widgets/commit/53b21725fd604a47a6cb4894ef2af0ff508d5cca))

- **utility**: Add scan index combobox widget
  ([`567b10c`](https://github.com/bec-project/bec_widgets/commit/567b10c137bf5f47d469b8884af9aa0710c4536a))

### Refactoring

- **curve_tree**: Use shared scan index combobox
  ([`d2b5c74`](https://github.com/bec-project/bec_widgets/commit/d2b5c74204d585b1a0f3d575aba10f2ea8aac7a3))


## v3.28.0 (2026-07-10)

### Features

- **ring_progress_bar**: Add set_progress_state for one-call ring + label updates
  ([`5b1dd82`](https://github.com/bec-project/bec_widgets/commit/5b1dd82c1bb5d3c8eaf976adbb0a7e73c889b4db))


## v3.27.0 (2026-07-10)

### Features

- **crosshair**: Add click-to-pin marker with frozen ROI profiles
  ([`d6445ce`](https://github.com/bec-project/bec_widgets/commit/d6445ce462b38fef89920b91bde72a8d1ffc89b6))

- **crosshair**: Keep the pin across data/scan resets
  ([`41c01e6`](https://github.com/bec-project/bec_widgets/commit/41c01e661215be9092e20f17966e635e03b80eb6))

- **crosshair**: Keep the pinned marker when the crosshair is toggled off
  ([`34e432e`](https://github.com/bec-project/bec_widgets/commit/34e432e0edf8b6e2c1429bfae4298c681a4557a6))

- **crosshair**: Pin crosshair has Intensity label for 2D
  ([`e3bb7f8`](https://github.com/bec-project/bec_widgets/commit/e3bb7f83684bc65bf227cd17e72161953a50a5e2))

- **crosshair**: Restore frozen ROI profiles when a pin is re-adopted
  ([`4a6c351`](https://github.com/bec-project/bec_widgets/commit/4a6c351be38d616c31560ac85635151e65a76324))

- **crosshair**: Update labels and ROI profiles on image changes
  ([`e013078`](https://github.com/bec-project/bec_widgets/commit/e013078976ccd5b796be0b32cc23163f6c96ed1e))


## v3.26.0 (2026-07-10)

### Features

- **dock_area**: Add ScanProgressBar to Utils selection menu
  ([`65d0b50`](https://github.com/bec-project/bec_widgets/commit/65d0b50bbb71c9ddff3c69409f0c245664ca8d91))


## v3.25.1 (2026-07-09)

### Bug Fixes

- **ide-explorer**: Improve check directory check
  ([`74469f2`](https://github.com/bec-project/bec_widgets/commit/74469f229906cff1f2e7d08f916aedda5d63ac54))

- **ide_explorer**: Expand user base path for scripts and macros
  ([`a341723`](https://github.com/bec-project/bec_widgets/commit/a341723352f51ec40aa090c3dc1e5105939ba29d))


## v3.25.0 (2026-07-09)

### Features

- Add feedback dialog
  ([`4d90869`](https://github.com/bec-project/bec_widgets/commit/4d90869ec21cf3031db19bf7c72d516be7dad158))


## v3.24.0 (2026-07-09)

### Features

- **qtermwidget**: Add clipboard shortcuts for copy and paste functionality
  ([`bcc3940`](https://github.com/bec-project/bec_widgets/commit/bcc39400e7ff3509d9cd349430c84f2a04839737))


## v3.23.0 (2026-07-08)

### Bug Fixes

- **scan_control**: Box cleanups
  ([`cd2141b`](https://github.com/bec-project/bec_widgets/commit/cd2141b27c0e67dc20000ac9a3c0d54e193f3f04))

### Features

- **flow_layout**: New flow layout added; implementation to ScanControl widget
  ([`1c05a17`](https://github.com/bec-project/bec_widgets/commit/1c05a17d5f98682099526e546fce6a6bfecd24e7))


## v3.22.3 (2026-07-07)

### Bug Fixes

- Add zoom level functionality to BecConsole and related tests
  ([`6d08f02`](https://github.com/bec-project/bec_widgets/commit/6d08f02d646fa8a0c9d29bbfc6180c2684bec926))

- Allow writing to shared terminal without ownership
  ([`f446dde`](https://github.com/bec-project/bec_widgets/commit/f446dde5a8746cc044492d26387ccf399d95e31e))

- Refactor zoom level handling in BecConsoleRegistry for improved clarity
  ([`6067311`](https://github.com/bec-project/bec_widgets/commit/60673117898209d8e896500176c885e645fcc82a))

- Set BEC shell as the default active tab in console dock
  ([`e530cba`](https://github.com/bec-project/bec_widgets/commit/e530cbaa41c5f8c13ad4f441f3eba6f40852e332))

- Update ctrl c for qtermwidget
  ([`c9d05e4`](https://github.com/bec-project/bec_widgets/commit/c9d05e42f73db3906f29d5b9a28b719e1e08471a))

- Update Ctrl+C handling in BecConsole to support shared terminal sessions
  ([`909211f`](https://github.com/bec-project/bec_widgets/commit/909211f484db3c5f178a6f0a69635beae687a68e))

### Chores

- Fix formatter
  ([`de6b795`](https://github.com/bec-project/bec_widgets/commit/de6b795591db9887a63f88a1d55aabe242be7a45))


## v3.22.2 (2026-07-07)

### Bug Fixes

- Remove deprecated docs
  ([`09dc178`](https://github.com/bec-project/bec_widgets/commit/09dc178826a5869c680e6da95e75ae229dbc7a81))


## v3.22.1 (2026-07-06)

### Bug Fixes

- Deprecate ShutterState
  ([`1dbeda3`](https://github.com/bec-project/bec_widgets/commit/1dbeda396c2b0d43d89b5c28e92c63e4b87908a8))


## v3.22.0 (2026-07-06)

### Features

- Replace app id with account is status label
  ([`c6a8c27`](https://github.com/bec-project/bec_widgets/commit/c6a8c27488553db7edee2e4179c9257c989bc8b7))


## v3.21.6 (2026-07-06)

### Bug Fixes

- **bec_dispatcher**: Update method to extract raw endpoints from info
  ([`7e92f33`](https://github.com/bec-project/bec_widgets/commit/7e92f335835e3c2506e2d92fefcb4f264fdcb63f))


## v3.21.5 (2026-07-06)

### Bug Fixes

- **logpanel**: Refresh log colors on theme change
  ([`dc46ae4`](https://github.com/bec-project/bec_widgets/commit/dc46ae4f931866c5eb68f3c20074e9e55d2f3ecb))


## v3.21.4 (2026-07-02)

### Bug Fixes

- **stop_button**: Improve emergency stop button test assertions and timing
  ([`7b3ccec`](https://github.com/bec-project/bec_widgets/commit/7b3ccec3527b77296b950f89d78ff675fbe17121))


## v3.21.3 (2026-07-01)

### Bug Fixes

- **device_combobox**: Include signals with write_access filter; include in scan control
  ([`c0a1f8e`](https://github.com/bec-project/bec_widgets/commit/c0a1f8e1ffb877022978ee2414bbb6762a1d3c85))


## v3.21.2 (2026-07-01)

### Bug Fixes

- **stop_button**: Enhance emergency stop functionality and update button behavior
  ([`49855b5`](https://github.com/bec-project/bec_widgets/commit/49855b569881cd64e97559a770022d09d52f6c35))


## v3.21.1 (2026-06-30)

### Bug Fixes

- Abort button should use request id
  ([`0b74408`](https://github.com/bec-project/bec_widgets/commit/0b74408ba08f462b762205c98c2bf2efdd2357ae))


## v3.21.0 (2026-06-30)

### Features

- Implement composite model selection in curve tree UI
  ([`99d416e`](https://github.com/bec-project/bec_widgets/commit/99d416effbb6a6875e4438e8bb88a4ecfdd9ba91))


## v3.20.1 (2026-06-30)

### Bug Fixes

- **actions**: Review adjustments
  ([`881da59`](https://github.com/bec-project/bec_widgets/commit/881da59786ca064ce1fe6d4d257cdcccadd5b2b6))

- **actions**: Switchabletoolbaraction exclusive behaviour; image base toolbar adjusted
  ([`8edc012`](https://github.com/bec-project/bec_widgets/commit/8edc01208ddb0dfc507c36178b55b4d52e264e17))


## v3.20.0 (2026-06-30)

### Features

- Add scan_id parameter and update_with_scan_history method to Heatmap class
  ([`5b33732`](https://github.com/bec-project/bec_widgets/commit/5b33732947887eeb379e96e88f08a58e0ca280f6))


## v3.19.1 (2026-06-29)

### Bug Fixes

- Correct fast and slow axis order in heatmap calculations and tests
  ([`9123f5b`](https://github.com/bec-project/bec_widgets/commit/9123f5be0083662b98d41172a6e7988c1a5a4207))


## v3.19.0 (2026-06-29)

### Features

- Add support for enabling/disabling experimental features in the app
  ([`9282522`](https://github.com/bec-project/bec_widgets/commit/92825223587dbcb0f49d7063eeb9514c60bf4162))

- Enable conditional loading of DeveloperView based on experimental features
  ([`9ce7e36`](https://github.com/bec-project/bec_widgets/commit/9ce7e360ab93b65ef9e3bb297722864584e92099))


## v3.18.2 (2026-06-27)

### Bug Fixes

- Migrate _convert_endpointinfo to public method
  ([`794de6a`](https://github.com/bec-project/bec_widgets/commit/794de6a2d974f585bef67fc4c2cdd9372404736c))


## v3.18.1 (2026-06-26)

### Bug Fixes

- Fetch rpc response manually
  ([`40d6e69`](https://github.com/bec-project/bec_widgets/commit/40d6e69fc9989544e09ffe64823d9a4ec502edd4))


## v3.18.0 (2026-06-24)

### Features

- Add GUI display availability check for SSH sessions
  ([`ee360ad`](https://github.com/bec-project/bec_widgets/commit/ee360adf3ae4fc4af75b09358f13f443af471432))


## v3.17.2 (2026-06-19)

### Bug Fixes

- Qt redis connector for separated connector
  ([`65d743a`](https://github.com/bec-project/bec_widgets/commit/65d743ab5ec6b5d2842eeeefc021a1ab34e4b930))

### Chores

- Move benchmark to end of workflow
  ([`4b7fd2a`](https://github.com/bec-project/bec_widgets/commit/4b7fd2aa4254f7e80a493e1aa71b81f8ea48c3a3))

- Rename buffered to managed
  ([`c9b6f5e`](https://github.com/bec-project/bec_widgets/commit/c9b6f5ecedb89ba219a124e674a6cb9cf9ff6e35))

### Continuous Integration

- Do not close stale issues
  ([`046e283`](https://github.com/bec-project/bec_widgets/commit/046e283dcfd11c436c18ebd4f9fdb2147b64efd1))


## v3.17.1 (2026-06-18)

### Bug Fixes

- **waveform**: Classify curves by signal class, not device readout priority
  ([`d623172`](https://github.com/bec-project/bec_widgets/commit/d6231726d6e287d0c637086387654be09d1316ec))

- **waveform**: Deprecation warning if device is using old device_async_readback
  ([`4ded287`](https://github.com/bec-project/bec_widgets/commit/4ded287788a00cc2d7948bda61d1cf5b90f75f9d))

- **waveform**: Log signals with shared endpoint
  ([`2458ac1`](https://github.com/bec-project/bec_widgets/commit/2458ac10746971f26ac658af419b125bdf14b934))

- **waveform**: Set up async curve subscriptions once per scan transition
  ([`bf61399`](https://github.com/bec-project/bec_widgets/commit/bf61399123c41d30cc09b5ec6287e86a0318a531))

- **waveform**: Support dynamic signals
  ([`9c4ff54`](https://github.com/bec-project/bec_widgets/commit/9c4ff5403d759774a1e9216ad9920f2e162a3c44))


## v3.17.0 (2026-06-17)

### Bug Fixes

- **beamline_states**: Listen to the updates of the scan interlock HLI for interlock enable/disable
  ([`fe305d5`](https://github.com/bec-project/bec_widgets/commit/fe305d5d077edcac806a73a6f185f79720bc499e))

- **beamline_states**: Support multiple accepted statuses in the scan interlock
  ([`2084edb`](https://github.com/bec-project/bec_widgets/commit/2084edb576497124b2d4d2aa1a4fa66ec8952956))

- **beamline_states**: Trigger on Warning checkbox in the setting of the beamline pill
  ([`73d49d9`](https://github.com/bec-project/bec_widgets/commit/73d49d9dfa6ac392a26271d469acf146b8d0812e))

### Features

- **beamline_states**: Add scan-interlock options to the add-state dialog
  ([`3cd37fe`](https://github.com/bec-project/bec_widgets/commit/3cd37fea26acf90a3712855dc63e881b8838df6d))

- **beamline_states**: Exempt scan-interlock states from display filters
  ([`beddfb1`](https://github.com/bec-project/bec_widgets/commit/beddfb14b2c93e09c0fb79d307f5d59d507b8a23))

- **beamline_states**: Integrate scan interlock into state manager and pills
  ([`87be649`](https://github.com/bec-project/bec_widgets/commit/87be6496ebf590c75cf79175ea53828bcc02d978))

- **beamline_states**: Order states by status severity within each section
  ([`90084db`](https://github.com/bec-project/bec_widgets/commit/90084db58085ef777c0c673152b99055c2e98f85))

- **elide_label**: General elide label
  ([`1fac492`](https://github.com/bec-project/bec_widgets/commit/1fac492b0bb4f195fc612102fad4eb10127fa0c1))

### Refactoring

- **beamline_states**: Beamline headed as separate widget, not in paint
  ([`2a8a726`](https://github.com/bec-project/bec_widgets/commit/2a8a7261be22929113d75242b961d1ee5fba1ccb))

- **beamline_states**: Drop idle_card_background from the manager
  ([`ecf3a37`](https://github.com/bec-project/bec_widgets/commit/ecf3a37cbf5e0770d41d65030cb4491bbde769fd))


## v3.16.1 (2026-06-16)

### Bug Fixes

- **property-editor**: Use QLocale territory API instead of deprecated country calls
  ([`7c2ea8b`](https://github.com/bec-project/bec_widgets/commit/7c2ea8b50b492eabc9e9ba4d6dbbb6253f59ba50))


## v3.16.0 (2026-06-15)

### Features

- **screenshot**: Add option to upload to SciLog
  ([`9146c51`](https://github.com/bec-project/bec_widgets/commit/9146c5194e0871b6f99a1b985a6d6b2e3fdd409c))


## v3.15.1 (2026-06-13)

### Bug Fixes

- **curve_tree**: Update header labels to reflect device and signal columns
  ([`68903fc`](https://github.com/bec-project/bec_widgets/commit/68903fc6ae2ffd3ac7b5394ba6cf9a4b2ce745e5))


## v3.15.0 (2026-06-12)

### Bug Fixes

- **beamline-states**: Better pydantic model handling
  ([`64cbf93`](https://github.com/bec-project/bec_widgets/commit/64cbf93d64895cc8af9522506512c4e8f5de939d))

- **bec_widget**: Removal of non existing TYPE check for old dock area
  ([`08650e8`](https://github.com/bec-project/bec_widgets/commit/08650e86a3d3aa1098514bad3d8119401ace1d3f))

- **device-input**: Align validity styling
  ([`6db198e`](https://github.com/bec-project/bec_widgets/commit/6db198e68422967c1c6d8ffb749b993e0e4975e1))

- **notification-banner**: Eventfilter guard for QStandartItem
  ([`d07d03c`](https://github.com/bec-project/bec_widgets/commit/d07d03c1be7b405e52126cfc507fdcd79093cb45))

- **notification-center**: Sync light theme styling
  ([`f78bc26`](https://github.com/bec-project/bec_widgets/commit/f78bc26a26bfebfc7df83a9c6cd7dd5c95a35d05))

- **pydantic**: Adoption to new ScanArgument refactor from bec
  ([`3dfed23`](https://github.com/bec-project/bec_widgets/commit/3dfed232efb8baff14ebe62b6b14e62e0a4acd36))

- **widget_it**: Device/signal combobox handler
  ([`434f9f5`](https://github.com/bec-project/bec_widgets/commit/434f9f561fca199aadc798db682a7e863a3246b3))

### Build System

- **bec**: Bump bec_lib and bec_ipython_client to v3.134
  ([`9550866`](https://github.com/bec-project/bec_widgets/commit/9550866b677bb304ab0ea490827d0d0c09064722))

### Features

- **beamline-states**: Add state manager widget
  ([`2546cc4`](https://github.com/bec-project/bec_widgets/commit/2546cc484d1c483fd45f1b80847a7e0200faba43))

- **beamline-states**: Collapse all functionality with cleanup of not used settings widgets if state
  is not dirty
  ([`768c138`](https://github.com/bec-project/bec_widgets/commit/768c138576ad924dfad334888583131cc452e4f0))

- **dock-area**: Expose beamline state manager
  ([`6aa1f7e`](https://github.com/bec-project/bec_widgets/commit/6aa1f7e74ae4497d449b03e600e5c3fbbfc34be0))

- **forms**: Add pydantic widget form
  ([`b20897f`](https://github.com/bec-project/bec_widgets/commit/b20897f4bf2c05653e57bd79c5e292883d1f8ee8))

- **forms**: Unified pydantic and scan control adapter for pydantic models
  ([`563603b`](https://github.com/bec-project/bec_widgets/commit/563603b80e52ec6746a57fa68b1f7b2dbc101439))

- **widget_io**: Register handler
  ([`7e6dca4`](https://github.com/bec-project/bec_widgets/commit/7e6dca49120fba480a8756a0cb951b88a2df3584))

### Refactoring

- **beamline-states**: Beamlinestatemanager widget moved to separate module
  ([`4bb7e81`](https://github.com/bec-project/bec_widgets/commit/4bb7e811dd514e69e9a507505b976c3b8de1d035))

- **colors**: Consolidate theme helpers
  ([`aca2c4a`](https://github.com/bec-project/bec_widgets/commit/aca2c4a7a50e85b0d0f61251f71bc097a258599f))

- **main-window**: Remove status-tip override
  ([`f6f590c`](https://github.com/bec-project/bec_widgets/commit/f6f590cabdfd66f4bb4f8095414db5d120b0f9a1))

- **notification_banner**: Remove defensive patterns
  ([`64ed28b`](https://github.com/bec-project/bec_widgets/commit/64ed28ba4f554958305cc9cf37da1a124ba2a99b))


## v3.14.0 (2026-06-11)

### Bug Fixes

- **bec_progress_bar**: Replace the custom paint event progressbar with native QProgressBar
  ([`007f930`](https://github.com/bec-project/bec_widgets/commit/007f9306a62f60cf66a268f608984b6a954b8653))

- **progress**: Scan progress reset on_scan_status in unified backend
  ([`3d93cf2`](https://github.com/bec-project/bec_widgets/commit/3d93cf2f01778a9825a94adcba44a26fbeaf4be4))

- **ring**: Progresssignal fetch logic back
  ([`e8bd803`](https://github.com/bec-project/bec_widgets/commit/e8bd80377e0bee40142c5cd0d4a9c35d35f2d950))

- **scan_control**: Remove parent from layout to prevent `QLayout: Attempting to add QLayout "" to
  ScanGroupBox "", which already has a layout`
  ([`e8e67f6`](https://github.com/bec-project/bec_widgets/commit/e8e67f68a2912c69a7df3d82daaa67fab3ae1139))

### Continuous Integration

- **child_repos**: Artifact logs upload if child pipelines fail
  ([`acfc1b4`](https://github.com/bec-project/bec_widgets/commit/acfc1b4b883b2a3cf0596c881489cb2c953dd219))

### Features

- **progress**: Progress is tracked from bec; unified progress backend
  ([`51f7652`](https://github.com/bec-project/bec_widgets/commit/51f7652b1fe59db6bf94a8183ae0e3a715601aa6))

### Refactoring

- **bec_progress**: Simplification of chunk radius calculation
  ([`e547ec7`](https://github.com/bec-project/bec_widgets/commit/e547ec71ae1f45db72d9b8cde0b5fe564466333c))

### Testing

- **e2e**: Increase rpc test_available_widgets timout back to 100
  ([`af125e2`](https://github.com/bec-project/bec_widgets/commit/af125e2222ff11a73f28dadb3a5d93e409ad010e))


## v3.13.5 (2026-06-02)

### Bug Fixes

- Change prints into proper logs
  ([`c8275fc`](https://github.com/bec-project/bec_widgets/commit/c8275fcfd5c920393df3aa201c32a632ac8086a5))

- **abort_button**: From __future__ import annotations
  ([`3796984`](https://github.com/bec-project/bec_widgets/commit/37969841822c8c38c23a1d8fca8e38aec684957b))

- **client_utils**: Increase default rpc timeout to 60s
  ([`07515d2`](https://github.com/bec-project/bec_widgets/commit/07515d24be6e930b1b40170fc710255914cb7454))

- **client_utils**: Stop output reader thread on shutdown
  ([`4572760`](https://github.com/bec-project/bec_widgets/commit/4572760b56ca2ab6435db3a6a4ba0d270e9008d1))

- **companion_app**: Disable logging of bec_lib.scan_items on widget side
  ([`bd66afb`](https://github.com/bec-project/bec_widgets/commit/bd66afb98dcb76ca87b0db1334df3c1af0a9dbad))

- **forms**: Gridlayout applied to widget which already has layout
  ([`1427c70`](https://github.com/bec-project/bec_widgets/commit/1427c70cfb6f84bbced7f72ec5cfa55ac0b9b742))

- **launch_window**: Exclude launcher check for non-parented widgets for BECMainWindow
  ([`ed68eb5`](https://github.com/bec-project/bec_widgets/commit/ed68eb5ac6b20cfc7ca2c0b91864dc54fb579499))

- **launcher**: Avoid orphan widgets detection and logging
  ([`9f94ca7`](https://github.com/bec-project/bec_widgets/commit/9f94ca7748d73a30622ecbaef384f4bc73a3d2fb))

- **logging**: Removed args/kwargs from logging messages
  ([`2fb7fb2`](https://github.com/bec-project/bec_widgets/commit/2fb7fb2ff487863c3bc931498496da74b25e52d8))

- **rpc**: Additional logs
  ([`e41e609`](https://github.com/bec-project/bec_widgets/commit/e41e60956b54890b70b3390b981196c9477abd93))

- **rpc**: Client/server rpc handshake for shutdown
  ([`8a180ea`](https://github.com/bec-project/bec_widgets/commit/8a180eaa7be5c1603d893cf3b50585f88f9b0c83))

- **rpc**: Log dispatcher receipt before qt callback
  ([`878745b`](https://github.com/bec-project/bec_widgets/commit/878745b99ac1e22c0fbddecc294e599469a2adfe))

- **rpc**: More robust shutdown section with PID logging
  ([`e42a982`](https://github.com/bec-project/bec_widgets/commit/e42a9824ccd54b71a3141aaf2aa4e02af6a13782))

- **rpc_server**: Log warning if rpc call is repeated
  ([`859563a`](https://github.com/bec-project/bec_widgets/commit/859563abb3e94ff55886e72db3177522900a89b8))

### Refactoring

- **client_utils**: Simplify PID fetching
  ([`154ae60`](https://github.com/bec-project/bec_widgets/commit/154ae6026a6471b7c1db42f7c2ff3dc7be4b4afb))

- **rpc**: Share logging helpers
  ([`8e1e282`](https://github.com/bec-project/bec_widgets/commit/8e1e282fac22ab6f726049758306c7ca17af70eb))


## v3.13.4 (2026-05-29)

### Bug Fixes

- **positioner_box**: Fix STOP button
  ([`9a58dba`](https://github.com/bec-project/bec_widgets/commit/9a58dba414d9eec32fd7de7fc64c97c38f020b84))


## v3.13.3 (2026-05-22)

### Bug Fixes

- **tests**: Rename description attribute to _description in FakeDevice
  ([`668b1bd`](https://github.com/bec-project/bec_widgets/commit/668b1bd9cd158fc12cff2c340d7317f30a212121))


## v3.13.2 (2026-05-22)

### Bug Fixes

- **tests**: Rename description attribute to _description in FakePositioner
  ([`c346bd0`](https://github.com/bec-project/bec_widgets/commit/c346bd0f18ce873ff5ca6c59150c9581c9edca8d))


## v3.13.1 (2026-05-21)

### Bug Fixes

- Use .show instead of .start
  ([`b4beb27`](https://github.com/bec-project/bec_widgets/commit/b4beb274da745da618f9b37ec241cd0109c088f1))

- **gui**: Replace window.show() with window.raise_window() and add hide() method
  ([`f7a48b5`](https://github.com/bec-project/bec_widgets/commit/f7a48b5f6a51d391dca26ca42d03bad4f278ff22))


## v3.13.0 (2026-05-21)

### Features

- **rpc-base**: Set default RPC timeout and allow customization
  ([`f03a5d9`](https://github.com/bec-project/bec_widgets/commit/f03a5d9e853bd62b8ec1bad1c1e112fe01befe70))


## v3.12.2 (2026-05-21)

### Bug Fixes

- **toggle**: Disable styling implemented
  ([`9eb0541`](https://github.com/bec-project/bec_widgets/commit/9eb05416ab68dcb88732dca8974c665030d34e0b))


## v3.12.1 (2026-05-21)

### Bug Fixes

- **device_input**: Correct cleanup unsubscribe
  ([`56427a7`](https://github.com/bec-project/bec_widgets/commit/56427a7f0c3a89fe847d415c8b45212e663434c4))

- **device_input**: Ensure callback is removed after cleanup
  ([`d99db7d`](https://github.com/bec-project/bec_widgets/commit/d99db7d04208945b86a39d65022b211ba093caed))

- **signal_combobox**: Signature matched for update_signals_from_filters
  ([`a976837`](https://github.com/bec-project/bec_widgets/commit/a976837cff612349f2a3f17900903c203bc3d250))


## v3.12.0 (2026-05-20)

### Bug Fixes

- **scan-control**: Filter out private scans from allowed scans
  ([`2dc0227`](https://github.com/bec-project/bec_widgets/commit/2dc0227d38f0e217e252a5e5751bafd60363a5a4))

- **scan-control**: Hide hidden scan arguments
  ([`2d8e1ee`](https://github.com/bec-project/bec_widgets/commit/2d8e1eed4d6503c42a38c8de910ddaa54132405d))

- **scan-control**: Reject unsupported scan input types
  ([`3b579e7`](https://github.com/bec-project/bec_widgets/commit/3b579e740f36c60c3635681a9b2c35b518498f58))

- **scan-control**: Skip duplicate visible scan kwargs
  ([`b8740c9`](https://github.com/bec-project/bec_widgets/commit/b8740c95941d36102f07a51d74a50e6f262a6646))

### Features

- Add support for new scan signatures including units
  ([`d5bf10e`](https://github.com/bec-project/bec_widgets/commit/d5bf10e21682ae8270078c7858a036bafbabf10e))


## v3.11.1 (2026-05-18)

### Bug Fixes

- **scan progressbar**: Fix device subscription cleanup
  ([`faa200b`](https://github.com/bec-project/bec_widgets/commit/faa200bf5c3cf0c5bebb9858700106899f583695))


## v3.11.0 (2026-05-15)

### Bug Fixes

- Remove device/signal line edit and abstraction layer for combobox/lineEdit
  ([`bb6c0bb`](https://github.com/bec-project/bec_widgets/commit/bb6c0bb08fc9802bec0d6b9994a76a5bcf2a3a81))

- **scan_control**: Scangroupbox enforce correct device combobox type in correct order
  ([`c47b246`](https://github.com/bec-project/bec_widgets/commit/c47b246a9fd5c9aff2512c2744b8ff19c87e6e03))

### Features

- **device_input**: Comboboxes can have line edit like autocomplete
  ([`3d934a8`](https://github.com/bec-project/bec_widgets/commit/3d934a8c3825b17319c3cb99750b96042e0bc230))

### Refactoring

- **device_input**: Consolidation of device/signal combobox logic; docsrtings added
  ([`daa1ba0`](https://github.com/bec-project/bec_widgets/commit/daa1ba020ce6d05800186d2467a496c1024e8aa5))


## v3.10.0 (2026-05-13)

### Documentation

- Fix link to doc page
  ([`0cd000d`](https://github.com/bec-project/bec_widgets/commit/0cd000dfa1bb6f1b4d286e5aab30299361f436f6))

### Features

- Bl plugin menu in BECDockArea
  ([`e22ab7e`](https://github.com/bec-project/bec_widgets/commit/e22ab7e4c10552e22aaaa9dbc30d098fbfa9c49c))


## v3.9.1 (2026-05-12)

### Bug Fixes

- Logpanel fixture overwriting xread
  ([`3c7834b`](https://github.com/bec-project/bec_widgets/commit/3c7834b492a5d2da13689f58b20caf38dda9ac1d))

- **scan_control**: Restore scan parameters from history are fetched on demand with button
  ([`acd35a2`](https://github.com/bec-project/bec_widgets/commit/acd35a278660ce4962167af6237b5d12007f0774))


## v3.9.0 (2026-05-12)

### Bug Fixes

- Test bw-generate-cli
  ([`085f9fa`](https://github.com/bec-project/bec_widgets/commit/085f9fa271a0a8e339bff83f235011ac4a9d29ea))

- **dock_area**: Icon fetching for toolbar import optimised
  ([`79931fa`](https://github.com/bec-project/bec_widgets/commit/79931faf554fd0978c54d6562aa1b5fc4ab823b2))

- **jupyter_console_widget**: Widget_handler API fix
  ([`6b3cebe`](https://github.com/bec-project/bec_widgets/commit/6b3cebe9cbdb5c02ae2aa14b0f624a51c9c2ca4c))

### Features

- Move to lazy widget import
  ([`5cc8242`](https://github.com/bec-project/bec_widgets/commit/5cc82425f07d76e881ae59a121a3af77f227bfee))

### Testing

- Fix available scans endpoint operation
  ([`bb1544e`](https://github.com/bec-project/bec_widgets/commit/bb1544ecb70612267e2b03ba041c6f656789d63c))


## v3.8.1 (2026-05-11)

### Bug Fixes

- **web_links**: Update documentation links in BECWebLinksMixin
  ([`9d92f8b`](https://github.com/bec-project/bec_widgets/commit/9d92f8b53a6ffe57a9dffad797580228023bf6e1))


## v3.8.0 (2026-05-01)

### Bug Fixes

- **dock_area**: Change to show_dialo=False for CLI profile baseline restore
  ([`0b1f0b4`](https://github.com/bec-project/bec_widgets/commit/0b1f0b4c262ff31469b7114b9f00bf0a7b85e8f2))

- **dock_area**: Cli call load_profile has restore_baseline kwarg
  ([`cc82597`](https://github.com/bec-project/bec_widgets/commit/cc825972c202cd9ded32f8b2d1ce5f822c2ebdba))

### Features

- **dock_area**: Add CLI restore current profile from baseline with optional confirmation dialog
  ([`17865a2`](https://github.com/bec-project/bec_widgets/commit/17865a2c338a4a1f944659dde4ec05c25a8dd963))


## v3.7.3 (2026-05-01)

### Bug Fixes

- **dock_area**: Profile names changed, default->baseline, user->runtime
  ([`dd32caf`](https://github.com/bec-project/bec_widgets/commit/dd32caf6e815fd1922b6aae84d00decad9dbf869))

### Testing

- **dock_area**: Remove low-value tests
  ([`717d74b`](https://github.com/bec-project/bec_widgets/commit/717d74b19e8c6960209190c47ba32732ffaa0094))


## v3.7.2 (2026-04-29)

### Bug Fixes

- **dock-area**: Avoid switching profile when saving new profile
  ([`73b44cf`](https://github.com/bec-project/bec_widgets/commit/73b44cffb219347cacb609f3b93068eda6701b42))

- **workspace-actions**: Use try/finally and restore previous blocked state in refresh_profiles
  ([`30ef255`](https://github.com/bec-project/bec_widgets/commit/30ef25533af9df5a9bd9e69808dc49fdf22f4318))

Agent-Logs-Url:
  https://github.com/bec-project/bec_widgets/sessions/004cb4bc-5015-485e-a803-1e63876b7024

Co-authored-by: wyzula-jan <133381102+wyzula-jan@users.noreply.github.com>

### Build System

- Add pytest-benchmark dependency
  ([`551d38d`](https://github.com/bec-project/bec_widgets/commit/551d38d90111361e64bfcf10a1409be71dd298bc))

### Chores

- Update header comments in script files to indicate AI generation
  ([`3f1aa80`](https://github.com/bec-project/bec_widgets/commit/3f1aa80756368454c3631cb6cf9d29db28af177a))

### Continuous Integration

- Add benchmark workflow
  ([`999b7a2`](https://github.com/bec-project/bec_widgets/commit/999b7a2321f2f222c04b056a2db4280f66de9c48))

- Fix benchmark upload
  ([`19b5c8f`](https://github.com/bec-project/bec_widgets/commit/19b5c8f724dbdb7421957c290f9213bf072392df))

- Increase threshold to 20 percent
  ([`409c9e5`](https://github.com/bec-project/bec_widgets/commit/409c9e5bfacdfc003f1bc8c9944f01798bd3818e))

### Testing

- Fix assertions after updating ophyd devices templates
  ([`a614d66`](https://github.com/bec-project/bec_widgets/commit/a614d662d6da716a49afb4ed3a3903f108210386))

Co-authored-by: Copilot <copilot@github.com>

- Remove references to "scan_motors" in tests
  ([`5056ef8`](https://github.com/bec-project/bec_widgets/commit/5056ef8946d03a20e802709d3fe81c84c195fe41))


## v3.7.1 (2026-04-21)

### Bug Fixes

- **heatmap**: Fix access to status from metadata
  ([`55694ff`](https://github.com/bec-project/bec_widgets/commit/55694ff2b96581e03c63c8b8e068e2db79bcf780))

### Testing

- Fix exit status and status access in tests
  ([`91afc77`](https://github.com/bec-project/bec_widgets/commit/91afc775d59b4ba31bed3585847a67c301acf9b0))


## v3.7.0 (2026-04-21)

### Features

- Move companion app to applications
  ([`0cf84cd`](https://github.com/bec-project/bec_widgets/commit/0cf84cd1d839ac4a39ffb5fb9ba57d432e04348a))

### Refactoring

- Cleanup of imports
  ([`3e77f54`](https://github.com/bec-project/bec_widgets/commit/3e77f540345f56b9f184a332fcdd50d4d4c8c621))


## v3.6.0 (2026-04-21)

### Bug Fixes

- Change resize mode to interactive
  ([`a5db2dc`](https://github.com/bec-project/bec_widgets/commit/a5db2dc340f3386e68b300fd4528a44f87cbbf97))

- Small usability changes
  ([`5a497c3`](https://github.com/bec-project/bec_widgets/commit/5a497c3598c2d8f27916d91d53c646d5d6d3a4a7))

### Features

- Add button/slot to pause/unpause logs
  ([`23e3644`](https://github.com/bec-project/bec_widgets/commit/23e3644619de958bcfdb8a0b2ee1f7c2ce05b235))

- Add logpanel to menu
  ([`2e8f43f`](https://github.com/bec-project/bec_widgets/commit/2e8f43fcac581cd1c227308198565d142a1bf276))

- Migrate logpanel to table model/view
  ([`09bb112`](https://github.com/bec-project/bec_widgets/commit/09bb1121d83bac1f6e4827daa476fbe7cd5b3a80))


## v3.5.1 (2026-04-20)

### Bug Fixes

- Don't assume attr exists if we timed out waiting for it
  ([`f7a1ee4`](https://github.com/bec-project/bec_widgets/commit/f7a1ee49a42c58ba315c8957b45a80d862ffe745))

### Refactoring

- Don't import real widgets in client
  ([`8e51c1a`](https://github.com/bec-project/bec_widgets/commit/8e51c1adb6a7658c54846794cf97b774cbac2193))


## v3.5.0 (2026-04-14)

### Bug Fixes

- Connect signals the correct way around
  ([`f562c61`](https://github.com/bec-project/bec_widgets/commit/f562c61e3cec3387f6821bad74403beeb3436355))

- Create new bec shell if deleted
  ([`1754e75`](https://github.com/bec-project/bec_widgets/commit/1754e759f0c59f2f4063f661bacd334127326947))

- Formatting in plugin template
  ([`fa2ef83`](https://github.com/bec-project/bec_widgets/commit/fa2ef83bb9dfeeb4c5fc7cd77168c16101c32693))

- **bec_console**: Persistent bec session
  ([`9b0ec9d`](https://github.com/bec-project/bec_widgets/commit/9b0ec9dd79ad1adc5d211dd703db7441da965f34))

### Features

- Add qtermwidget plugin and replace web term
  ([`02cb393`](https://github.com/bec-project/bec_widgets/commit/02cb393bb086165dc64917b633d5570d02e1a2a9))

### Refactoring

- Code cleanup
  ([`bda5d38`](https://github.com/bec-project/bec_widgets/commit/bda5d389651bb2b13734cd31159679e85b1bd583))


## v3.4.4 (2026-04-14)

### Bug Fixes

- Check duplicate stream sub
  ([`c7de320`](https://github.com/bec-project/bec_widgets/commit/c7de320ca564264a31b84931f553170f25659685))

- Check for duplicate subscriptions in GUIClient
  ([`37747ba`](https://github.com/bec-project/bec_widgets/commit/37747babda407040333c6bd04646be9a49e0ee81))

- Make gui client registry callback non static
  ([`32f5d48`](https://github.com/bec-project/bec_widgets/commit/32f5d486d3fc8d41df2668c58932ae982819b285))

- Remove staticmethod subscription
  ([`0ff1fdc`](https://github.com/bec-project/bec_widgets/commit/0ff1fdc81578eec3ffc5d4030fca7b357a0b4c2f))


## v3.4.3 (2026-04-13)

### Bug Fixes

- Set OPHYD_CONTROL_LAYER to dummy for tests
  ([`5e84d3b`](https://github.com/bec-project/bec_widgets/commit/5e84d3bec608ae9f2ee6dae67db2e3e1387b1f59))


## v3.4.2 (2026-04-01)

### Bug Fixes

- Allow admin user to pass deployment group check
  ([`e6c8cd0`](https://github.com/bec-project/bec_widgets/commit/e6c8cd0b1a1162302071c93a2ac51880b3cf1b7d))

- **bec-atlas-admin-view**: Fix atlas_url to bec-atlas-prod.psi.ch
  ([`242f893`](https://github.com/bec-project/bec_widgets/commit/242f8933b246802f5f3a5b9df7de07901f151c82))

### Testing

- Add tests for admin access
  ([`2dab16b`](https://github.com/bec-project/bec_widgets/commit/2dab16b68415806f3f291657f394bb2d8654229d))


## v3.4.1 (2026-04-01)

### Bug Fixes

- **hover_widget**: Make it fancy + mouse tracking
  ([`e25b660`](https://github.com/bec-project/bec_widgets/commit/e25b6604d195804bbd6ea6aac395d44dc00d6155))

- **ring**: Changed inheritance to BECWidget and added cleanup
  ([`2f75aae`](https://github.com/bec-project/bec_widgets/commit/2f75aaea16a178e180e68d702cd1bdf85a768bcf))

- **ring**: Hook update hover to update method
  ([`90ecd8e`](https://github.com/bec-project/bec_widgets/commit/90ecd8ea87faf06c3f545e3f9241f403b733d7eb))

- **ring**: Minor general fixes
  ([`6775509`](https://github.com/bec-project/bec_widgets/commit/677550931b28fbf35fd55880bf6e001f7351b99b))

- **ring_progress_bar**: Added hover mouse effect
  ([`96b5179`](https://github.com/bec-project/bec_widgets/commit/96b5179658c41fb39df7a40f4d96e82092605791))

### Testing

- **ring_progress_bar**: Add unit tests for hover behavior
  ([`6e5f6e7`](https://github.com/bec-project/bec_widgets/commit/6e5f6e7fbb6f9680f6d026e105e6840d24c6591c))


## v3.4.0 (2026-03-26)

### Bug Fixes

- **lmfit_dialog**: Compact layout size policy for better alignment panel UX
  ([`31389a3`](https://github.com/bec-project/bec_widgets/commit/31389a3dd0c7b1c671acdf49ae50b08455f466a7))

- **waveform**: Alignment panel indicators request autoscale if updated
  ([`a292375`](https://github.com/bec-project/bec_widgets/commit/a2923752c27ad7b9749db3d309fe288747b85acb))

### Features

- **waveform**: 1d alignment mode panel
  ([`a486c52`](https://github.com/bec-project/bec_widgets/commit/a486c52058b4edbea00ad7bb018f1fa2822fb9c6))


## v3.3.4 (2026-03-24)

### Bug Fixes

- **lmfit_dialog**: Dialog compact adjustment and cleanup of stale methods
  ([`f67b60a`](https://github.com/bec-project/bec_widgets/commit/f67b60ac98cd87ed8391fee8545eb8064a068e67))

- **lmfit_dialog**: Fix cpp object deleted
  ([`5ec59d5`](https://github.com/bec-project/bec_widgets/commit/5ec59d5dbb75e3a9deb488b0affaf8cb704242b9))

- **lmfit_dialog**: Fix fit_curve_id type annotation and remove_dap_data selection behavior
  ([`05c38d9`](https://github.com/bec-project/bec_widgets/commit/05c38d9b82cc6dfaec8f5abf8e0ececa5d001524))

Co-authored-by: wyzula-jan <133381102+wyzula-jan@users.noreply.github.com>

Agent-Logs-Url:
  https://github.com/bec-project/bec_widgets/sessions/97395c0e-0271-4cdf-b39f-f3117d21bfa3


## v3.3.3 (2026-03-23)

### Bug Fixes

- **positioner_box**: Remove CompactPopupWidget inheritance
  ([`da400d2`](https://github.com/bec-project/bec_widgets/commit/da400d20b672236241ce3a4480481ac6a5df1b2e))


## v3.3.2 (2026-03-22)

### Bug Fixes

- Typos
  ([`3d29a67`](https://github.com/bec-project/bec_widgets/commit/3d29a67c0b2175f2f29b8e5a7befce55f3d28fd3))


## v3.3.1 (2026-03-20)

### Bug Fixes

- **dap_combobox**: Added safeguard for no DAP models
  ([`79af15a`](https://github.com/bec-project/bec_widgets/commit/79af15a88b993cd5b6bf730796f995f20cf6f188))

- **dap_combobox**: Rewritten as proper combobox
  ([`90222f3`](https://github.com/bec-project/bec_widgets/commit/90222f30821f822eb24b0179401d4e43050e0156))


## v3.3.0 (2026-03-20)

### Bug Fixes

- Fix black 2026 formatting
  ([`d4ecefd`](https://github.com/bec-project/bec_widgets/commit/d4ecefd80a6ab944b4da51c1ee35e5dea67770f2))

- **actions**: Allow minimum icon size for actions in toolbar
  ([`de941d1`](https://github.com/bec-project/bec_widgets/commit/de941d1bc565e444f84696b1de046d50b62f3c1b))

- **admin-view**: Generate RPC interface for AdminView
  ([`137e572`](https://github.com/bec-project/bec_widgets/commit/137e572a942281a9c7478a6be83f815848917e26))

- **admin-widget**: Cleanup and minor improvements
  ([`0c6f3f8`](https://github.com/bec-project/bec_widgets/commit/0c6f3f8352e7318a4f0579c83066b5b433fd1144))

- **admin_view**: Minor changes
  ([`48c9c83`](https://github.com/bec-project/bec_widgets/commit/48c9c83bb0c9432905d347b2d2cf46c05e58c098))

- **bec-atlas-admin-view**: Fix connect_slot for dispatcher
  ([`23c146b`](https://github.com/bec-project/bec_widgets/commit/23c146b3e6bbbabfb35f1892bc8653a65652ae6a))

- **login-dialog**: Remove login_dialog
  ([`d1a1d85`](https://github.com/bec-project/bec_widgets/commit/d1a1d85abd3331ebab696580c692c69b71482f37))

- **main-app**: Fix id for main-app init of AdminView
  ([`b14b046`](https://github.com/bec-project/bec_widgets/commit/b14b04688284eb875ea4469765786834e74fceb3))

- **main-app**: Skip on_enter/exit hooks if darkmodebutton clicked
  ([`f565deb`](https://github.com/bec-project/bec_widgets/commit/f565deb71db8fa5206fa2b4eea436e5055030bbc))

- **pyproject**: Add PyJWT as dependency
  ([`889e9c0`](https://github.com/bec-project/bec_widgets/commit/889e9c0994a960b93c93143b6dc5845dc96f9f96))

- **RPC**: Fix rpc access
  ([`8e53ae2`](https://github.com/bec-project/bec_widgets/commit/8e53ae2d3938e9c0a4c11082300156994447faaf))

### Features

- **admin-view**: Add admin view to views
  ([`63059a4`](https://github.com/bec-project/bec_widgets/commit/63059a4ef897a919f296c68ada066e0b228f8248))

- **bec-atlas-admin-view**: Add http service through QNetworkAccessManager
  ([`1770873`](https://github.com/bec-project/bec_widgets/commit/17708730fcff41713638c17d0cc1f5d9d0b75122))

- **bec-atlas-admin-view**: Add initial admin view
  ([`ec58fbd`](https://github.com/bec-project/bec_widgets/commit/ec58fbd6d859058f518b88ba15670a3a715c3cc3))

- **bec-atlas-admin-view**: Add login dilaog
  ([`1384a32`](https://github.com/bec-project/bec_widgets/commit/1384a329abf873b5496e540a542088c7f13b7270))

- **experiment-selection**: Add experiment selection widget
  ([`598c453`](https://github.com/bec-project/bec_widgets/commit/598c453a1876cebc2482d55bf6c2728ec247def0))

### Refactoring

- Address review comments
  ([`a7a9458`](https://github.com/bec-project/bec_widgets/commit/a7a9458180c18bf2bba652c2ff8a68875af36a22))

- Cleanup widgets
  ([`895b318`](https://github.com/bec-project/bec_widgets/commit/895b3189904778c269200365b264a32ff15dda21))

- Fix formatting, running black 2026.1
  ([`ab223d5`](https://github.com/bec-project/bec_widgets/commit/ab223d5fdc00b1a7bc9fd61abce5fabe4409654b))

- **admin-view**: Refactor experiment selection, http service, admin view, and add main view
  ([`3a17a24`](https://github.com/bec-project/bec_widgets/commit/3a17a249ed179fb8a11591f948c7b6338e10a60d))

- **atlas-http-service**: Rename AtlasEndpoints
  ([`2b0f575`](https://github.com/bec-project/bec_widgets/commit/2b0f575733412a96e54dff2dca15082d64caf7ee))

- **fuzzy-search**: Unify is_match for fuzzy search
  ([`d4afcb6`](https://github.com/bec-project/bec_widgets/commit/d4afcb68324f63ac8aea7cc3b2c82e79d2e643ca))

### Testing

- **bec-atlas-admin-view**: Complement tests for BECAtlasAdminView, ExperimentSelection,
  BECAtlasHTTPService
  ([`df44d9b`](https://github.com/bec-project/bec_widgets/commit/df44d9b50eb289a7851579c64a2a8c0e2363b06a))

- **bec-atlas-http-service**: Add tests for http service
  ([`34e80ee`](https://github.com/bec-project/bec_widgets/commit/34e80ee8f9a2b2373c97ae7cde90690ab6fb37ce))


## v3.2.4 (2026-03-19)

### Bug Fixes

- **main_app**: Setapplicationname("bec")
  ([`28be696`](https://github.com/bec-project/bec_widgets/commit/28be696f7c7d9762c742c6d5fb5b03867d5e92ea))


## v3.2.3 (2026-03-16)

### Bug Fixes

- Check adding parent for filesystemmodel
  ([`b9145d7`](https://github.com/bec-project/bec_widgets/commit/b9145d762cdf946f184834928a6404f21b4802a9))

- Refactor client mock with global fakeredis
  ([`37a5dc2`](https://github.com/bec-project/bec_widgets/commit/37a5dc2e9eeb447d174f4d7087051672f308c84c))

### Continuous Integration

- Fix path for uploading logs on failure
  ([`1351fcd`](https://github.com/bec-project/bec_widgets/commit/1351fcd47b909c1a33cb389c096041eb1449e3d3))


## v3.2.2 (2026-03-16)

### Bug Fixes

- **image**: Disconnecting of 2d monitor
  ([`4c9d7fd`](https://github.com/bec-project/bec_widgets/commit/4c9d7fddce7aa5b7f13a00ac332bd54b301e3c28))


## v3.2.1 (2026-03-16)

### Bug Fixes

- **e2e**: Bec dock rpc fixed synchronization
  ([`e061fa3`](https://github.com/bec-project/bec_widgets/commit/e061fa31a9a5e5c00e44337d7cc52c51d8e259b5))

- **e2e**: Bec shell excluded from e2e testing
  ([`974f259`](https://github.com/bec-project/bec_widgets/commit/974f25997d68d13ff1063026f9e5c4c8dd4d49f3))

- **e2e**: Timeout for maybe_remove_dock_area
  ([`718f995`](https://github.com/bec-project/bec_widgets/commit/718f99527c3bebb96845d3305aba69434eb83f77))


## v3.2.0 (2026-03-11)

### Features

- **curve, waveform**: Add dap_parameters for lmfit customization in DAP requests
  ([`14d51b8`](https://github.com/bec-project/bec_widgets/commit/14d51b80169f5a060dd24287f3a6db9a4b41275a))

- **waveform**: Composite DAP with multiple models
  ([`b4f6f5a`](https://github.com/bec-project/bec_widgets/commit/b4f6f5aa8bcd0f6091610e8f839ea265c87575e0))


## v3.1.4 (2026-03-11)

### Bug Fixes

- **profile_utils**: Renamed to fetch widgets settings
  ([`53e5ec4`](https://github.com/bec-project/bec_widgets/commit/53e5ec42b8b33397af777f418fbd8601628226a6))

### Build System

- Increased minimal version of bec and bec qthemes
  ([`7e0e391`](https://github.com/bec-project/bec_widgets/commit/7e0e391888f2ee4e8528ccb3938e36da4c32f146))


## v3.1.3 (2026-03-09)

### Bug Fixes

- **monaco_dock**: Optimization, removal of QTimer, eventFilter replaced by signal/slot
  ([`278d8de`](https://github.com/bec-project/bec_widgets/commit/278d8de058c2f5c6c9aa7317e1026651d7a4acd3))


## v3.1.2 (2026-03-06)

### Bug Fixes

- **dock_area**: Remove old AdvancedDockArea references
  ([`4382d5c`](https://github.com/bec-project/bec_widgets/commit/4382d5c9b1fdac4048692eec53dd43127d67467b))

### Build System

- **deps**: Update isort requirement
  ([`8463b32`](https://github.com/bec-project/bec_widgets/commit/8463b327923f853cfa1462bc22be1e83d4fd9a75))


## v3.1.1 (2026-03-06)

### Bug Fixes

- **positioner box**: Include username in scan queue request
  ([`419c01b`](https://github.com/bec-project/bec_widgets/commit/419c01bdd4e80d927761634b03723319b0a58694))

### Build System

- Update min bec dependency to 3.106
  ([`e2daf2e`](https://github.com/bec-project/bec_widgets/commit/e2daf2e89cd25d4dcedd4895299dbbdc6b7e354f))

- **deps**: Upgrade to black 26
  ([`e157f0d`](https://github.com/bec-project/bec_widgets/commit/e157f0d7c9bb5b4d93f63ebe6f9a715a314aa1f4))

### Refactoring

- **black**: Black 26 applied
  ([`d4e037f`](https://github.com/bec-project/bec_widgets/commit/d4e037f3384765e7bb8fb020cecbf3db24fc7494))

### Testing

- Fix import of bec_lib json extended
  ([`ef12331`](https://github.com/bec-project/bec_widgets/commit/ef1233163cb7c3229630543fe88dbceaccd09297))


## v3.1.0 (2026-03-06)

### Bug Fixes

- **forms**: Use FieldInfo title for label text in _add_griditem method
  ([`5e34c8a`](https://github.com/bec-project/bec_widgets/commit/5e34c8a3518f24722267b3cde2dd9d3494e350b0))

- **scan metadata**: Set scan_name to current scan if empty in form data
  ([`72e66cf`](https://github.com/bec-project/bec_widgets/commit/72e66cf57f1d47851728448e2e0f776cd8e278f2))

### Features

- **bec_queue**: Add tooltip support for user metadata in queue display
  ([`56f16b6`](https://github.com/bec-project/bec_widgets/commit/56f16b63528b5a50f5a2e2d2e9dd93f3993e50e4))

- **scan control**: Wrap metadata form in a group box for better organization
  ([`e6b41b4`](https://github.com/bec-project/bec_widgets/commit/e6b41b4e92a1ffd0494c2bde6a782347c2364114))

- **scan queue**: Add scan name to queue
  ([`ab3efdb`](https://github.com/bec-project/bec_widgets/commit/ab3efdbd0a0a80293ba2121e78ea319ddbbd8f82))

- **StrFormItem**: Set placeholder text from spec description
  ([`ac824f6`](https://github.com/bec-project/bec_widgets/commit/ac824f6b83178e34f015c296008d7a1e21c70878))

### Testing

- Adjust metadata assertions to new schema defaults
  ([`75697f5`](https://github.com/bec-project/bec_widgets/commit/75697f5b1faefb5cfcbc1b753d3f505d69339559))

- Adjust metadata assertions to new schema defaults
  ([`2697496`](https://github.com/bec-project/bec_widgets/commit/26974965151748c57334f350e21f3b610f92e011))


## v3.0.0 (2026-03-06)

### Bug Fixes

- 'any' type annotations
  ([`9c4a544`](https://github.com/bec-project/bec_widgets/commit/9c4a54493adc94afe5d43db5e8cbb8d565670af2))

- Add metadata to scan control export
  ([`17e678b`](https://github.com/bec-project/bec_widgets/commit/17e678b0ad1739490e901f3dbf7180d99c96950c))

- Address copilot review
  ([`a1a400f`](https://github.com/bec-project/bec_widgets/commit/a1a400f5409213ee1ab2f7cc9f8da7a2b612972d))

- Adjust ring progress bar to ads
  ([`7fd7f67`](https://github.com/bec-project/bec_widgets/commit/7fd7f67857e23b04759cf23993a99f4701121f95))

- Don't wait forever
  ([`c1d0e43`](https://github.com/bec-project/bec_widgets/commit/c1d0e435d5dd9965dbafd5bf469327c7f7620cfd))

- Removal of old BECDock import
  ([`92ae5fc`](https://github.com/bec-project/bec_widgets/commit/92ae5fc7fbf3a55068e2b42d3f66134baeb71766))

- Remove manual stylesheet deletion/override
  ([`8bbd519`](https://github.com/bec-project/bec_widgets/commit/8bbd519559c857cdc9f51e9507994e7aa4b07af1))

- Remove singleShots from BECConnector and adjustments of dock area logic
  ([`e26a90c`](https://github.com/bec-project/bec_widgets/commit/e26a90c62fa6c176bf4425867d1cb895a6fad7cd))

- Sanitize name space util for bec connector and ads
  ([`beca23e`](https://github.com/bec-project/bec_widgets/commit/beca23e14e18445f6ee440e8c55b57f4180a36c9))

- Tooltip logic and disable button on running scan
  ([`fa56fc8`](https://github.com/bec-project/bec_widgets/commit/fa56fc88026521f6f13690c4ec621c79e318f434))

- **_OverlayEventFilter**: Fix typo
  ([`a9f92cf`](https://github.com/bec-project/bec_widgets/commit/a9f92cf15547d207a614a1ed08b5d763a569fe59))

- **advanced_dock_area**: Cli API adjustments docs + names
  ([`6883982`](https://github.com/bec-project/bec_widgets/commit/6883982bf67c5fff02d72fbe39425af39bc3a65e))

- **advanced_dock_area**: Empty profile is always empty
  ([`aba67d3`](https://github.com/bec-project/bec_widgets/commit/aba67d3129581c85467ddd83211a03ea51c157a3))

- **advanced_dock_area**: Ensure the general profile exists when launched first time
  ([`7d2760e`](https://github.com/bec-project/bec_widgets/commit/7d2760eab8e5494992adb1452705f58619842d30))

- **advanced_dock_area**: New profiles are saved with quickselect as default
  ([`0d6b94a`](https://github.com/bec-project/bec_widgets/commit/0d6b94aaecb56e51bdc1ff930079b6c5535798de))

- **advanced_dock_area**: Profile behaviour adjusted, cleanup of the codebase
  ([`22df7bb`](https://github.com/bec-project/bec_widgets/commit/22df7bb5320c3b1808ab21e6354350838f5acb63))

- **advanced_dock_area**: Remove all widgets when loading new profiles
  ([`b841cfb`](https://github.com/bec-project/bec_widgets/commit/b841cfbc5f5021c1f9bea03e7fe88713506f66a7))

- **advanced_dock_area**: Remove widget from dock area by object name
  ([`8f44213`](https://github.com/bec-project/bec_widgets/commit/8f44213ecccca882f22b8738baef28b68d99c381))

- **advanced_dock_area**: Removed non-functional dock_list and dock_map from RPC
  ([`88b6e01`](https://github.com/bec-project/bec_widgets/commit/88b6e015bf1ab3b56db843ec13a6473ad67c4acc))

- **advanced_dock_area**: Removed the singleShot for load_initial_profile
  ([`3236dfb`](https://github.com/bec-project/bec_widgets/commit/3236dfb07f477fb87bcbcd0ee983781d5281beb6))

- **advanced_dock_area**: Replace sanitize_namespace with slugify
  ([`013b916`](https://github.com/bec-project/bec_widgets/commit/013b916ca3beb7a47db9009b9e07250ae52979b1))

- **basic_dock_area**: Delete_all will also delete floating docks
  ([`6b2b42f`](https://github.com/bec-project/bec_widgets/commit/6b2b42f21afa98d4ee5cb9d969aaa21cfc633f4e))

- **basic_dock_area**: Removed the singleShot usage
  ([`6cff8d7`](https://github.com/bec-project/bec_widgets/commit/6cff8d7a41f6f08908c3dd20fd563ab2612976e3))

- **bec_connector**: Use RPC register to fetch all connections
  ([`56b1e66`](https://github.com/bec-project/bec_widgets/commit/56b1e6687f4ce56e7c836678d397d1ca0fbec459))

- **bec_connector**: Widget_removed and name_established signals added
  ([`389a93f`](https://github.com/bec-project/bec_widgets/commit/389a93f8d07d44c17772e6183ee129db7692bd89))

- **bec_widget**: Improved qt enums; grab safeguard
  ([`f38cd3e`](https://github.com/bec-project/bec_widgets/commit/f38cd3e3a043151ce25f91d9a6b325a6c6ac5103))

- **bec_widgets**: Adapt to bec_qthemes 1.0; themes can be only applied on living Qt objects
  ([`b0cd619`](https://github.com/bec-project/bec_widgets/commit/b0cd619d7dff8f7ce7bc37ea6acea9473b2273d8))

- **becconnector**: Ophyd thread killer on exit + in conftest
  ([`0b9e5c1`](https://github.com/bec-project/bec_widgets/commit/0b9e5c15afb8b6f271992cb70c235c2be44c24a8))

- **becconnector**: Sanitize the setObjectName from qobject inheritance
  ([`7507f27`](https://github.com/bec-project/bec_widgets/commit/7507f27d686300a2b42c80dc06f3c78142c7ef84))

- **busy-loader**: Adjust busy loader and tests
  ([`94faaba`](https://github.com/bec-project/bec_widgets/commit/94faaba24d45a1ff971879486fa044fce49d2d5c))

- **CLI**: Change the default behavior of launching the profiles in CLI
  ([`b43b6e8`](https://github.com/bec-project/bec_widgets/commit/b43b6e844b4f178f9636b325aee0ce4fa2152199))

- **CLI**: Dock_area can be created from CLI with specific profile or empty
  ([`9c66dd5`](https://github.com/bec-project/bec_widgets/commit/9c66dd59914e2c8964f811f4e7e522fd3ae75633))

- **cli**: Rpc API from any folder
  ([`b29648e`](https://github.com/bec-project/bec_widgets/commit/b29648e10b0ea7931ad216221f231b77ab8998d8))

- **client**: Abort, reset, stop button removed from RPC access
  ([`c923f79`](https://github.com/bec-project/bec_widgets/commit/c923f7929370c3ac721dfa84d7cafcd0aa406c92))

- **client**: Client API regenerated
  ([`7083f94`](https://github.com/bec-project/bec_widgets/commit/7083f94f467ad4d40bea57dcdc96c75aa3690910))

- **client_utils**: Delete is deleting window and its content
  ([`be55bf2`](https://github.com/bec-project/bec_widgets/commit/be55bf20c1295c1e710457638c1bc7154b23011e))

- **client_utils**: Safeguard for accessing gui.new and launcher if GUIServer not running
  ([`4d41be6`](https://github.com/bec-project/bec_widgets/commit/4d41be61b546931c728b584f190aa4de3f418dd3))

- **colors**: Added logger to the apply theme
  ([`1f363d9`](https://github.com/bec-project/bec_widgets/commit/1f363d9bd4e6f7a01edcbe5d0049560459d184d0))

- **colors**: More benevolent fetching of colormap names, avoid hardcoded wrong colormap mapping
  from GradientWidget from pg
  ([`cd9c7ab`](https://github.com/bec-project/bec_widgets/commit/cd9c7ab079bee1623a93ff63142cac8ebf61facd))

- **dark_mode_button**: Rpc access disabled
  ([`4fc2522`](https://github.com/bec-project/bec_widgets/commit/4fc252220d3a22f52b1148ba64045f5884d59182))

- **dark_mode_button**: Skip settings added
  ([`1c18810`](https://github.com/bec-project/bec_widgets/commit/1c18810e5faf0de96bb7381db3d8c4bcd2596596))

- **developer widget**: Save before executing a scripts
  ([`d085f65`](https://github.com/bec-project/bec_widgets/commit/d085f651532f84e720506745dbd44b80fb05a4be))

- **device-form-dialog**: Adapt device-form-dialog ophyd validation test
  ([`36be529`](https://github.com/bec-project/bec_widgets/commit/36be5292da1a2c30ef9a8493ad49f361d878c23a))

- **device-form-dialog**: Adapt DeviceFormDialog to run validation of config upon editing/adding a
  config, and forward validation results
  ([`7c28364`](https://github.com/bec-project/bec_widgets/commit/7c283645948999f6a6b2e480418e5c8c7f158fb5))

- **device-init-progress-bar**: Fix ui format for device init progressbar
  ([`caba3a5`](https://github.com/bec-project/bec_widgets/commit/caba3a55f3a7a62a74f8f36b14a960e9c0fe0981))

- **device-manager**: Fix minor icon synchronization bugs
  ([`1d654bd`](https://github.com/bec-project/bec_widgets/commit/1d654bd8bdaac581a934cb9bab5a64a9021b4972))

- **device-manager-display-widget**: Fix error message popup on cancelling upload
  ([`fa49322`](https://github.com/bec-project/bec_widgets/commit/fa49322d1fd94ec4235c435dd6ca5e5234cd6bcc))

- **device-manager-display-widget**: Remove devices from ophyd validation after upload to BEC
  ([`7805c7a`](https://github.com/bec-project/bec_widgets/commit/7805c7a1916d8d153881eaf6b96825a010ad6a9c))

- **device-progress-bar**: Remove stretch in content layout
  ([`3fe6a00`](https://github.com/bec-project/bec_widgets/commit/3fe6a00708c459595b2eedb2a902c4ca5cae7171))

- **device_combobox**: Public flag for valid input
  ([`6c73307`](https://github.com/bec-project/bec_widgets/commit/6c73307bb43dfc2ae6181bd4be3854b7e198eb1d))

- **device_input_widgets**: Removed RPC access
  ([`940face`](https://github.com/bec-project/bec_widgets/commit/940face1187a0d3480ca3d64c061550271ff54e4))

- **dock_area**: Profile management with empty profile, applied across the whole repo
  ([`963941a`](https://github.com/bec-project/bec_widgets/commit/963941a788c1ce8a5def15b9a9d930ef9c62f41e))

- **dock_area**: Tabbed dock have correct parent
  ([`a632f35`](https://github.com/bec-project/bec_widgets/commit/a632f35c40e8323378f2464a6a82a484edf4ff33))

- **dock_area**: The old BECDockArea(pg) removed and replaces by AdvancedDockArea(ADS)
  ([`a6583ad`](https://github.com/bec-project/bec_widgets/commit/a6583ad53f6a1004af1a87904517d97a52801116))

- **dock_area**: Widget_map and widget_list by default returns only becconnector based widgets
  ([`3a5317b`](https://github.com/bec-project/bec_widgets/commit/3a5317be53d21130203a534b0dbf6bbef2d1a1c8))

- **editors**: Vscode widget removed
  ([`48387c0`](https://github.com/bec-project/bec_widgets/commit/48387c0ad9234f5f7600644eb12fa12c6d29efa7))

- **FakeDevice**: Add _info dict
  ([`2992939`](https://github.com/bec-project/bec_widgets/commit/2992939b0fa504418fe06173c11702e9dd4f3ce2))

- **general_app**: Old general app example removed
  ([`3ebac55`](https://github.com/bec-project/bec_widgets/commit/3ebac55e2d6aabf971d818fddb53430a690a7392))

- **guided-tour**: Fix skip past invalid step for 'prev' step
  ([`7bcdc31`](https://github.com/bec-project/bec_widgets/commit/7bcdc31f119b7b0996c7eac75008cef0b6e880ff))

- **heatmap**: Devices are saved as SafeProperties
  ([`6baf196`](https://github.com/bec-project/bec_widgets/commit/6baf1962faa0628ba872790e6cb34565bc7d0d7c))

- **heatmap**: Interpolation of the image moved to separate thread
  ([`323c8d5`](https://github.com/bec-project/bec_widgets/commit/323c8d5bc00f12b2d032f3da5daa47ef3e4774bc))

- **heatmap**: Interpolation thread is killed only on exit, logger for dandling thread
  ([`6fc524c`](https://github.com/bec-project/bec_widgets/commit/6fc524c819903eedd690adcb09f7aa70ee4d2248))

- **launch_window**: Argument to start with the gui class
  ([`3c16909`](https://github.com/bec-project/bec_widgets/commit/3c16909a875337efdec9e984f952c390ce99cfb4))

- **launch_window**: Launch geometry for widgets launched from launcher to 80% of the primary screen
  as default
  ([`6459281`](https://github.com/bec-project/bec_widgets/commit/6459281387c8f1287347b9569a77aa1e9444013c))

- **launch_window**: Logic for showing launcher
  ([`d9b7285`](https://github.com/bec-project/bec_widgets/commit/d9b728584fb7e96ebac1c0f29f713290c0092556))

- **launch_window**: Processevents removed
  ([`c61d00e`](https://github.com/bec-project/bec_widgets/commit/c61d00e761851a67003921c2ad689238e360ad77))

- **main_app**: Center the application window on the screen
  ([`96a52a0`](https://github.com/bec-project/bec_widgets/commit/96a52a0cb0fb248e83303ee89182fe4ebeb29e75))

- **main_app**: Dock area from main app shares the workspace name with the CLI one to reuse the
  profiles created in the cli companion window
  ([`06745e0`](https://github.com/bec-project/bec_widgets/commit/06745e0511d3ad4e261119118c7767f92bd884a5))

- **main_app**: Refactor main function and update script entry point in pyproject.toml
  ([`7ccfcc9`](https://github.com/bec-project/bec_widgets/commit/7ccfcc9f52c6ddaf65c350d474bac7260e3dd059))

- **main_app**: Rpc access refined
  ([`5bcf440`](https://github.com/bec-project/bec_widgets/commit/5bcf440be7172f8c3cadc7cd1d95251c176d33d1))

- **main_app**: Temporarily disable IDE view
  ([`bfc9f19`](https://github.com/bec-project/bec_widgets/commit/bfc9f1947234b87835d2cde87f961a00b1a0990d))

- **main_app**: The dock area view implemented as a viewBase
  ([`ab9688d`](https://github.com/bec-project/bec_widgets/commit/ab9688d2b551e4b3525fe9aed76afd772b835b05))

- **main_window**: Cleanup adjusted with shiboken6
  ([`06cb187`](https://github.com/bec-project/bec_widgets/commit/06cb187d1a030e24d62c5a8e01978ba68f4812df))

- **main_window**: Delete on close
  ([`522934f`](https://github.com/bec-project/bec_widgets/commit/522934f8cd814c07fde8c62635f2f63ed716e00e))

- **main_window**: Parent fixed for notification broker
  ([`947bf63`](https://github.com/bec-project/bec_widgets/commit/947bf63e03b3cbdfe2fd8ab803c83175c7bc599b))

- **main_window**: Removed general forced cleanup
  ([`cab4227`](https://github.com/bec-project/bec_widgets/commit/cab422777c50151b94da71a45a9bda0e1ce2804d))

- **main_window**: Safeguard of fetching the launcher from the main window if GUIServer is not
  running
  ([`f8be437`](https://github.com/bec-project/bec_widgets/commit/f8be43741a5c100a976d2f84c3dc7607938c847e))

- **main_window**: Scan progress bar rpc not exposed
  ([`04b448e`](https://github.com/bec-project/bec_widgets/commit/04b448e1832796616002a1ea26028e3d42aca9b1))

- **monaco dock**: Update last focused editor when closing
  ([`3631fc2`](https://github.com/bec-project/bec_widgets/commit/3631fc26499853015ff58283c2b8913aa9a36334))

- **monaco widget**: Reset current_file
  ([`c53d4c0`](https://github.com/bec-project/bec_widgets/commit/c53d4c0ad7b4c423eaa13828e2b38a04751f148e))

- **monaco_dock**: Update editor metadata handling and improve open_file method
  ([`3136477`](https://github.com/bec-project/bec_widgets/commit/31364772bd7fcccbc118061d0b601a9f1121bcb0))

- **motor_map**: X/y motor are saved in properties
  ([`96060fc`](https://github.com/bec-project/bec_widgets/commit/96060fca53f3426dbc43f1ae5d8ebdd7acc39100))

- **ophyd-validation**: Add device_manager_ds argument if available for ophyd validation
  ([`338ff45`](https://github.com/bec-project/bec_widgets/commit/338ff455cccfc1e8a3b0638fdcc4f1d807f0b6ca))

- **positioner_box**: Layout HV centered and size taken from the ui file
  ([`6113deb`](https://github.com/bec-project/bec_widgets/commit/6113debc6c1d95a50b7522144fdc820380ae2e28))

- **qt_ads**: Pythons stubs match structure of PySide6QtAds
  ([`2f9d6d5`](https://github.com/bec-project/bec_widgets/commit/2f9d6d59eee32e373acc0df8a38b426d8142562b))

- **rpc**: Rpc flags adjustment for MainApp and DeveloperWidget
  ([`5b15c75`](https://github.com/bec-project/bec_widgets/commit/5b15c75b88707f450bfa194d9eed3d726e101981))

- **rpc_register**: Listing only valid connections
  ([`38eb244`](https://github.com/bec-project/bec_widgets/commit/38eb2441cdf677939354c7066f854c22cf261932))

- **rpc_server**: Add check for rpc_exposed to serialize_object
  ([`0eabd0f`](https://github.com/bec-project/bec_widgets/commit/0eabd0f72be6247073382d0df02776d30c35a1aa))

- **rpc_server**: Removed unused get _get_becwidget_ancestor
  ([`047ff2b`](https://github.com/bec-project/bec_widgets/commit/047ff2bef77ca14f060b3b0bc21f78b880535faa))

- **rpc_server**: Use single shot instead of processEvents to avoid dead locks
  ([`84d6653`](https://github.com/bec-project/bec_widgets/commit/84d6653d1993dd4bebb98fcbf0d1a0dd94119502))

- **scatter waveform**: Fix tab order for settings panel
  ([`08e1985`](https://github.com/bec-project/bec_widgets/commit/08e19858eadb738358465c9f2a202529d1ccbe45))

- **scatter_waveform**: Devices and entries saved as properties
  ([`7ab8e0c`](https://github.com/bec-project/bec_widgets/commit/7ab8e0c2ed4f1b49e943f7ec64d3984ede6e134a))

- **scatter_waveform**: Modernization of scatter waveform settings dialog
  ([`dea73a9`](https://github.com/bec-project/bec_widgets/commit/dea73a97c9f78560e9f11290ba442152cc955057))

- **scatter_waveform**: Remove curve_json from the properties
  ([`f6712e8`](https://github.com/bec-project/bec_widgets/commit/f6712e8bb855566ca0f308ae3d5bf5109d98d792))

- **screen_utils**: Screen utilities added and fixed sizing for widgets from launch window and main
  app
  ([`fb55e72`](https://github.com/bec-project/bec_widgets/commit/fb55e72713a2209575c555c9dd8c025a0349e795))

- **server**: Gui server can reach shutdown, logic moved to becconnector
  ([`0d05839`](https://github.com/bec-project/bec_widgets/commit/0d05839e9e3f4c61fc318aa44721436afcebf06f))

- **signal-label**: Fix signal label cleanup, missing parent in constructors
  ([`72639e7`](https://github.com/bec-project/bec_widgets/commit/72639e7e5fa01ceac6cc864c01cea73f4ddca441))

- **signal_combo_box**: Get_signal_name added; remove duplicates from heatmap and scatter waveform
  settings;
  ([`66a9510`](https://github.com/bec-project/bec_widgets/commit/66a95102dd33dbac5575a3b0d99c4c99c42cce4a))

- **signal_label**: Dispatcher unsubscribed in the cleanup
  ([`90ba505`](https://github.com/bec-project/bec_widgets/commit/90ba505c10e7ee60d82abb578c7f691cf1125e9a))

- **toggle**: Move toggle to theme colors
  ([`375d131`](https://github.com/bec-project/bec_widgets/commit/375d131109d37ea7b49aa354b624b0dd8fea89ee))

- **view**: Based on BECWidgets
  ([`3d049d6`](https://github.com/bec-project/bec_widgets/commit/3d049d67a9303b20862150b3622c4121d4a72b32))

- **web_console**: Added startup kwarg
  ([`55c8a57`](https://github.com/bec-project/bec_widgets/commit/55c8a57e71653299f3fd66ca7aafca8f32c7aacc))

- **widget_state_manager**: Added shiboken check
  ([`338b9e1`](https://github.com/bec-project/bec_widgets/commit/338b9e1aa7216d9d38449633fe9d4fffce13ee90))

- **widget_state_manager**: Filtering of not wanted properties
  ([`7ea4352`](https://github.com/bec-project/bec_widgets/commit/7ea4352a09349e606c97edb72eccf6e683684cf8))

- **widget_state_manager**: Properties_to_skip are not restored even if in ini file
  ([`84c7360`](https://github.com/bec-project/bec_widgets/commit/84c7360bb8a63426d584a522d6a8969810536d2a))

- **widget_state_manager**: State manager can save all properties recursively to already existing
  settings
  ([`98e2979`](https://github.com/bec-project/bec_widgets/commit/98e29792a2620a9e88c770cd69d7cad88cc94252))

- **widgets**: Processevent removed from widgets using it
  ([`a56bd57`](https://github.com/bec-project/bec_widgets/commit/a56bd572a000e47dd7d1d2a458dac676e67ec21e))

- **widgets**: Removed isVisible from all SafeProperties
  ([`b72bf4a`](https://github.com/bec-project/bec_widgets/commit/b72bf4a0f9a67c104cd86c66e9160ab9f0a40c01))

### Build System

- Pyside6-qtads; bec_qtheme V1; dependencies updated and adjusted
  ([`562001c`](https://github.com/bec-project/bec_widgets/commit/562001c08cdc3ca9fbe28aaed8b6a83921426f97))

- **deps**: Update bec-qthemes requirement
  ([`4a44ede`](https://github.com/bec-project/bec_widgets/commit/4a44ede8fe02b4c513ec419f85cb447f58dfdf86))

Updates the requirements on [bec-qthemes](https://github.com/bec-project/bec_qthemes) to permit the
  latest version. - [Release notes](https://github.com/bec-project/bec_qthemes/releases) -
  [Changelog](https://github.com/bec-project/bec_qthemes/blob/main/CHANGELOG.md) -
  [Commits](https://github.com/bec-project/bec_qthemes/compare/v0.7.0...v1.3.3)

--- updated-dependencies: - dependency-name: bec-qthemes dependency-version: 1.3.3

dependency-type: direct:production ...

Signed-off-by: dependabot[bot] <support@github.com>

### Code Style

- Wrap progress bar in widget to fix background
  ([`793779d`](https://github.com/bec-project/bec_widgets/commit/793779db68c9725fae767d6cd0096c89a4caa700))

### Continuous Integration

- Add artifact upload
  ([`d301fdf`](https://github.com/bec-project/bec_widgets/commit/d301fdfeb237acd61fd579a0e8147f2037df62d5))

- Cancel previous CI run for PR or branch
  ([`37298c2`](https://github.com/bec-project/bec_widgets/commit/37298c21c3b76667459f2a62453692e99ff8191e))

- Install ttyd
  ([`b6d70c3`](https://github.com/bec-project/bec_widgets/commit/b6d70c34df29d2f44e7f5da88cb0daaef39ceed1))

- Use shared issue sync action instead of local version
  ([`c9a8e64`](https://github.com/bec-project/bec_widgets/commit/c9a8e64217d3c2047a4a8f5e2348c0a725a0066a))

### Features

- Add export and load settings methods to BECConnector; add SafeProperty safe getter flag
  ([`5435fec`](https://github.com/bec-project/bec_widgets/commit/5435fec68a11caa83e8566cde21ad382729e6792))

- Add guided tour docs to device-manager-view
  ([`fcb4306`](https://github.com/bec-project/bec_widgets/commit/fcb43066e4abe469e0f06163b4abcce6e0d9250b))

- Add SafeConnect
  ([`4b5a45c`](https://github.com/bec-project/bec_widgets/commit/4b5a45c320d701e6878d6af7259c530596118053))

- Attach config cancellation to closeEvent
  ([`c1443fa`](https://github.com/bec-project/bec_widgets/commit/c1443fa27afc63c69c4b56cf8be7eb2792704784))

- Guided tour for main app
  ([`3ffdf11`](https://github.com/bec-project/bec_widgets/commit/3ffdf11c3e419d71e22c484c618eec51e9168f9d))

- **actions**: Actions can be created with label text with beside or under alignment
  ([`9c3a6e1`](https://github.com/bec-project/bec_widgets/commit/9c3a6e1691fd02230651a4d871911f365d4a3129))

- **ads**: Add pyi stub file to provide type hints for ads
  ([`4c4fc25`](https://github.com/bec-project/bec_widgets/commit/4c4fc25a42be9bc8ecce6f550c4f357372233289))

- **advanced_dock_area**: Added ads based dock area with profiles
  ([`d25314e`](https://github.com/bec-project/bec_widgets/commit/d25314e6eeb6323a6ffcde3c119f7b1bc0ebed16))

- **advanced_dock_area**: Created DockAreaWidget base class; profile management through namespaces;
  dock area variants
  ([`58b88ef`](https://github.com/bec-project/bec_widgets/commit/58b88efcb66627f9e9c3c9de65366d55465e1e44))

- **advanced_dock_area**: Floating docks restore with relative geometry
  ([`440cecd`](https://github.com/bec-project/bec_widgets/commit/440cecddf740a5f320f53771b93a148fb3be544b))

- **advanced_dock_area**: Instance lock for multiple ads in same session
  ([`bcaf013`](https://github.com/bec-project/bec_widgets/commit/bcaf013d2b5b45830cc37079b7d0f388ead98bc1))

- **advanced_dock_area**: Ui/ux for profile management improved, saving directories logic adjusted
  ([`7305498`](https://github.com/bec-project/bec_widgets/commit/730549847563b552887a5529b2b0fed308ed8b98))

- **bec-login**: Add login widget in material design style
  ([`b798ea2`](https://github.com/bec-project/bec_widgets/commit/b798ea2340a6aa8c0325a1cd1995eba028279816))

- **bec_widget**: Attach/detach method for all widgets + client regenerated
  ([`82dbf31`](https://github.com/bec-project/bec_widgets/commit/82dbf31da54288b7228bc5c7bdc271a8178f8d02))

- **bec_widget**: Save screenshot to bytes
  ([`ed2651a`](https://github.com/bec-project/bec_widgets/commit/ed2651a914a283dc7cc45a9bf185d2a4e053d307))

- **becconnector**: Added rpc_passthrough_children flag in addition to rpc_exposed
  ([`010373f`](https://github.com/bec-project/bec_widgets/commit/010373fd5b334c6616efce467608356b36c2130b))

- **becconnector**: Exposed rpc flag added to the BECConnector
  ([`de6c628`](https://github.com/bec-project/bec_widgets/commit/de6c6284ad6d73b40137e9bba56e748c59a4ade9))

- **busy_loader**: Busy loader added to bec widget base class
  ([`92c15a7`](https://github.com/bec-project/bec_widgets/commit/92c15a7f829fa3f0b69cf5584ac45a21dce0b01d))

- **client_utils**: Theme can be changed from the CLI
  ([`c1d4758`](https://github.com/bec-project/bec_widgets/commit/c1d4758e4ca33d094fabdfbd4e024a2836f2fa9a))

- **color**: Add relative luminance calculation
  ([`a84b924`](https://github.com/bec-project/bec_widgets/commit/a84b924162280fc6b6ca31af511b78c4f5baafc9))

- **developer_view**: Add developer view
  ([`bdef594`](https://github.com/bec-project/bec_widgets/commit/bdef594b5885b5fab60ef94addbce1ab771c4244))

- **developer_widget**: Add signal connection for focused editor changes to disable run button for
  macro files
  ([`fa79179`](https://github.com/bec-project/bec_widgets/commit/fa79179f89f048aeee0a3947350f3a7bc2169d9f))

- **device-initialization-progress-bar**: Add progress bar for device initialization
  ([`5deafb9`](https://github.com/bec-project/bec_widgets/commit/5deafb97979eb1a2e8bcba3321dfd1a15553a5da))

- **device-manager**: Add DeviceManager Widget for BEC Widget main applications
  ([`a6357af`](https://github.com/bec-project/bec_widgets/commit/a6357af8ffda640eaee1c1c75c3a4bdf0c5de068))

- **device_combobox**: Device filter added based on its signal classes
  ([`fbddf4a`](https://github.com/bec-project/bec_widgets/commit/fbddf4a28442dab6e9e4585aa0c3a0131d6bdf7b))

- **dm-view**: Initial device manager view added
  ([`9e4be38`](https://github.com/bec-project/bec_widgets/commit/9e4be38c0b8b6e654313bf232a597d09978d2436))

- **generate_cli**: Rpc API from content widget can be merged with the RPC API of the container
  widget statically
  ([`758956b`](https://github.com/bec-project/bec_widgets/commit/758956be098d6629a0cd641b1525965ebfe19345))

- **guided_tour**: Add guided tour
  ([`9b753c1`](https://github.com/bec-project/bec_widgets/commit/9b753c1f24419292790ca60e4bd55bb1aa5e1a70))

- **help-inspector**: Add help inspector widget
  ([`5ac629d`](https://github.com/bec-project/bec_widgets/commit/5ac629de8c7bbdf0e2c07c9a7cf25e430cd031c1))

- **image**: Modernization of image widget
  ([`80c0dfa`](https://github.com/bec-project/bec_widgets/commit/80c0dfa4f28e3eb2c6f944a517c92f822f51266d))

- **jupyter_console_window**: Adjustment for general usage
  ([`66f3e51`](https://github.com/bec-project/bec_widgets/commit/66f3e517f0fb8fa1ea678ec09ef852d5b8a63d51))

- **main_app**: Main app with interactive app switcher
  ([`b30e1e4`](https://github.com/bec-project/bec_widgets/commit/b30e1e4c5e182903721fe7c16a8069f2c95704d3))

- **motor_map**: Motor selection adopted to splitter action
  ([`168bb3c`](https://github.com/bec-project/bec_widgets/commit/168bb3cb77ca3a270a958f4f941445383c8bec99))

- **plot_base**: Plot_base, image and heatmap widget adopted to property-toolbar sync
  ([`dd69578`](https://github.com/bec-project/bec_widgets/commit/dd69578b912b44130d33427fa8d5d948889e8c07))

- **SafeProperty**: Safeproperty emits property_changed signal
  ([`7cce3bd`](https://github.com/bec-project/bec_widgets/commit/7cce3bd54210f82a5cf68e6219ea073e972234d6))

- **signal_combobox**: Extended that can filter by signal class and dimension of the signal
  ([`cfd6bde`](https://github.com/bec-project/bec_widgets/commit/cfd6bde268cea5bd119354db8b6ab1661b575293))

- **toolbar**: Splitter action added
  ([`0752f3d`](https://github.com/bec-project/bec_widgets/commit/0752f3d6a9cd9b080bf87464eac9eb05f99f108f))

- **toolbar**: Toolbar can be synced with the property_changed for toggle actions
  ([`4357d98`](https://github.com/bec-project/bec_widgets/commit/4357d984c8f89fa51bc0c8d9a217b2a2028e3ca9))

- **web console**: Add support for shared web console sessions
  ([`5e111cf`](https://github.com/bec-project/bec_widgets/commit/5e111cfc54f2771a0ff5080a77bb4ac5b491bc8f))

- **widget_hierarchy_tree**: Widget displaying parent child hierarchy from the app widgets
  ([`5f46fa0`](https://github.com/bec-project/bec_widgets/commit/5f46fa09943017fdadbe12522b38a2733d5b6001))

- **widget_highlighter**: Reusable separate widget highlighter
  ([`8b782ac`](https://github.com/bec-project/bec_widgets/commit/8b782ac302b4ccbfe768c066c3c9fbe31fdace75))

- **widget_io**: Widget hierarchy can grap all bec connectors from the widget recursively
  ([`db83576`](https://github.com/bec-project/bec_widgets/commit/db83576346980eef59b5366bc07258edcbf6333b))

### Performance Improvements

- **heatmap**: Thread worker optimization
  ([`f98a5de`](https://github.com/bec-project/bec_widgets/commit/f98a5de7e9f154e6e9fc65a257776c9dec74eb84))

### Refactoring

- Add extra tour steps, add enter button
  ([`2826919`](https://github.com/bec-project/bec_widgets/commit/2826919c5a330e2ba9666cfec1f9561b4cfd4bcf))

- Global refactoring to use device-signal pair names
  ([`b93fbc5`](https://github.com/bec-project/bec_widgets/commit/b93fbc5cd31dbaa1bf4b18b9d30e3463ea539f72))

- Improvements to enum access
  ([`19b7310`](https://github.com/bec-project/bec_widgets/commit/19b73104337a100cef39936dd7ec5c32c346f99b))

- **advanced_dock_area**: Change remove_widget to delete
  ([`eda30e3`](https://github.com/bec-project/bec_widgets/commit/eda30e31396ec1e34c13be047564de334d9a5c6f))

- **bec_main_window**: Main app theme renamed to View
  ([`37bfad7`](https://github.com/bec-project/bec_widgets/commit/37bfad7174982f7c3489e38cf715615719b34862))

- **busy-loader**: Refactor busy loader to use custom widget
  ([`332ca20`](https://github.com/bec-project/bec_widgets/commit/332ca205c12c445513472a25366699e870e5a879))

- **busy-loager**: Improve eventFilter to avoid crashs if target or overlay is None.
  ([`229da62`](https://github.com/bec-project/bec_widgets/commit/229da6244ae2bb2521ff0257db1772e5cceeee59))

- **developer_view**: Changed to use DockAreaWidget
  ([`4d40918`](https://github.com/bec-project/bec_widgets/commit/4d40918b7c84c833d46287fec365d1810683adec))

- **developer_widget**: Enhance documentation and add missing imports
  ([`5e0c376`](https://github.com/bec-project/bec_widgets/commit/5e0c3767742bcac8b39972d0972db0580c1863cd))

- **device-form-dialog**: Use native QDialogButtonBox instead of GroupBox layout
  ([`12b4d3a`](https://github.com/bec-project/bec_widgets/commit/12b4d3a9e0ffe0539d5884bbedf4f14349a5e117))

- **dock_area**: Change name to BECDockArea
  ([`71ed2d3`](https://github.com/bec-project/bec_widgets/commit/71ed2d353acc0e68eaef1fa55474db0b8e1f1eb9))

- **guided-tour**: Add support for QTableWidgetItem
  ([`83489b7`](https://github.com/bec-project/bec_widgets/commit/83489b7519f41b75f2d3f2cdcf31b0075e41d52d))

- **main_app**: Adapted for DockAreaWidget changes
  ([`ac850ec`](https://github.com/bec-project/bec_widgets/commit/ac850ec650695c12a77e0e8e598094d740312a89))

- **main_app**: Simpler id and object name management
  ([`654aeb7`](https://github.com/bec-project/bec_widgets/commit/654aeb711626f0f85d288cd3c0a85d69ad2826d8))

- **monaco_dock**: Changed to use DockAreaWidget
  ([`ed0d34a`](https://github.com/bec-project/bec_widgets/commit/ed0d34a60f8348a970da71d77801154ea70c24c6))

- **ophyd-validation**: Allow option to keep device visible after successful validation
  ([`89d5c5a`](https://github.com/bec-project/bec_widgets/commit/89d5c5abdb0081e29d2c31ae6ded75a3f9abe0ff))

- **widget_io**: Hierarchy logic generalized
  ([`00bf01c`](https://github.com/bec-project/bec_widgets/commit/00bf01c1290c4ead6d8270942fbfda2cbd7e9873))

### Testing

- Fix test
  ([`de835e8`](https://github.com/bec-project/bec_widgets/commit/de835e81d8cf0ec6d3bca9d07ac21d4737666e31))

- **config-communicator**: Add test for cancel action
  ([`24701c2`](https://github.com/bec-project/bec_widgets/commit/24701c2a270520de739e4615d0f52a6386bbadc0))

- **device-form-dialog**: Adapt tests
  ([`f827e77`](https://github.com/bec-project/bec_widgets/commit/f827e77e870109b21e10b4cc28d6c09b8f77b2a6))

- **device-manager**: Use mocked client for tests
  ([`836fedd`](https://github.com/bec-project/bec_widgets/commit/836fedd50e4fdb66bd7614a55c8e0f95a14c3fac))

- **device-manager-view**: Improve test coverage for device-manager-view
  ([`4edc571`](https://github.com/bec-project/bec_widgets/commit/4edc57158be30d2500ad04d1b015bc8627cfb873))

- **e2e**: Raise with widget name
  ([`3f76ade`](https://github.com/bec-project/bec_widgets/commit/3f76ade6289a75b76d7a5f67e9d72175378bedbe))

- **script_tree**: Improve hover event handling with waitUntil
  ([`6296055`](https://github.com/bec-project/bec_widgets/commit/6296055c664070b8caeffda3c7047774bd692691))

- **widget_io**: Add dedicated unit tests for iter_widget_tree and helper methods
  ([`041afc6`](https://github.com/bec-project/bec_widgets/commit/041afc68b1c7202a4609149e6f0e212fca629c87))

Co-authored-by: wyzula-jan <133381102+wyzula-jan@users.noreply.github.com>


## v2.45.14 (2026-01-23)

### Bug Fixes

- **bec_status**: Adjust bec status widget to info and version signature
  ([`709ffd6`](https://github.com/bec-project/bec_widgets/commit/709ffd6927dceb903cbd0797fc162e56aef378c1))

### Continuous Integration

- Use auth.token instead of login_or_token
  ([`0349c87`](https://github.com/bec-project/bec_widgets/commit/0349c872612ab0506e5662b813e78200a76d7590))

### Testing

- **device config**: Validate against pydantic
  ([`de8fe3b`](https://github.com/bec-project/bec_widgets/commit/de8fe3b5f503ace17b0064d2ce9f54662b0fb77e))

- **scan control**: Avoid strict length comparisons
  ([`d577fac`](https://github.com/bec-project/bec_widgets/commit/d577fac02fed11b2b1c44704c04fd111c2fed1d3))


## v2.45.13 (2025-12-17)

### Bug Fixes

- **scan queue**: Adjustments for changes to the pydantic model of the scan queue
  ([`01c6e09`](https://github.com/bec-project/bec_widgets/commit/01c6e092b9cd46ae056c43e8c6576f7a570cce80))


## v2.45.12 (2025-12-16)

### Bug Fixes

- **heatmap**: Flush image if config changes during scan
  ([`e0fd976`](https://github.com/bec-project/bec_widgets/commit/e0fd97616d370722e2ebf12d0f93862ac35cb20d))

- **heatmap**: Grid scan image correctly map to scan positions
  ([`6af8a5c`](https://github.com/bec-project/bec_widgets/commit/6af8a5cbfe0f97327b31039033d3e6946388347c))

- **heatmap**: More robust logic for fast and slow axis in grid scan
  ([`d876ca7`](https://github.com/bec-project/bec_widgets/commit/d876ca72bc50f967f0872eb777f2378a3db68ddf))


## v2.45.11 (2025-12-15)

### Bug Fixes

- **waveform**: Support for AsyncMultiSignal
  ([`cd11a6c`](https://github.com/bec-project/bec_widgets/commit/cd11a6cce33f3c0642984ae6b2d159c7441e22c6))


## v2.45.10 (2025-12-10)

### Bug Fixes

- **devices**: Minor fix to comply with new config helper in bec_lib
  ([`04f1ff4`](https://github.com/bec-project/bec_widgets/commit/04f1ff4fe7869215f010bf73f7271e063e21f2a2))


## v2.45.9 (2025-12-09)

### Bug Fixes

- **rpc**: Add expiration to GUI registry state updates
  ([`5fc96bd`](https://github.com/bec-project/bec_widgets/commit/5fc96bd299115c1849240bae3b37112aad8f5a54))


## v2.45.8 (2025-12-08)

### Bug Fixes

- **notification_banner**: Backwards compatibility to push messages from Broker to Centre as dict
  ([`440e778`](https://github.com/bec-project/bec_widgets/commit/440e778162ebb359fc33be26e3d22f99b4f9dcfe))

- **notification_banner**: Better contrast in light mode
  ([`5c90983`](https://github.com/bec-project/bec_widgets/commit/5c90983dd4c3ff96e5625ebda0054a1ac1256227))

- **notification_banner**: Expired messages are hidden in notification center but still accessible
  ([`4171de1`](https://github.com/bec-project/bec_widgets/commit/4171de1e454c4832513ca599c0fd0eaa365c7c32))

- **notification_banner**: Formatted error messages fetched directly from BECMessage; do not repreat
  notifications ids
  ([`fdeb8fc`](https://github.com/bec-project/bec_widgets/commit/fdeb8fcb0f223d64933f2791585756527c2f41ed))


## v2.45.7 (2025-12-08)

### Bug Fixes

- Handle none in literal combobox
  ([`ce8e5f0`](https://github.com/bec-project/bec_widgets/commit/ce8e5f0bec7643c9f826e06f987775de95abb91d))


## v2.45.6 (2025-11-27)

### Bug Fixes

- **curve**: Update dap curves if data are set manually
  ([`b72f0dc`](https://github.com/bec-project/bec_widgets/commit/b72f0dc6e8474a65c83f7e2c938fc6356b7b5f3a))


## v2.45.5 (2025-11-26)

### Bug Fixes

- Remove ghost widgets in scan metadata
  ([`0a80bd0`](https://github.com/bec-project/bec_widgets/commit/0a80bd0a9279cef1136a04c252c97e624ef2e779))


## v2.45.4 (2025-11-24)

### Bug Fixes

- **main_window**: Removed hiding scan progressbar animation
  ([`40cbf7f`](https://github.com/bec-project/bec_widgets/commit/40cbf7fe4f834a1a65306e54b3882d2c0495f90a))

- **web_links**: Fixed link to bec widget issues from gitlab to github
  ([`7d5e702`](https://github.com/bec-project/bec_widgets/commit/7d5e702a11043ed96a8cb97fce6b2162681e8fab))


## v2.45.3 (2025-11-17)

### Bug Fixes

- **fakeredis**: Add support for additional args
  ([`c945567`](https://github.com/bec-project/bec_widgets/commit/c9455672b58b9df101ccd0d80a169bdf6c707f34))


## v2.45.2 (2025-11-17)

### Bug Fixes

- **test**: Removed duplicate test in crosshair
  ([`d00d786`](https://github.com/bec-project/bec_widgets/commit/d00d786399bca516b8030b9de881b674140bf439))

### Build System

- Pyqtgraph pin to 0.13.7
  ([`a4c465d`](https://github.com/bec-project/bec_widgets/commit/a4c465dcaf8cb03962dec1e360b7b832a9a5c780))


## v2.45.1 (2025-11-14)

### Bug Fixes

- **waveform**: Async_readback can accept 0D data
  ([`bb3cea7`](https://github.com/bec-project/bec_widgets/commit/bb3cea7fe800cd5375de5351a72e0944dc86861f))


## v2.45.0 (2025-11-10)

### Chores

- Add third-party license notice
  ([`617f2df`](https://github.com/bec-project/bec_widgets/commit/617f2df2af41db7692c42d0e10bce4968f36fb94))

### Features

- **waveform**: Dap curve can be attached to custom and history curves
  ([`198684c`](https://github.com/bec-project/bec_widgets/commit/198684c65d9565e8985156b426b8ef98dcc687cc))


## v2.44.0 (2025-11-05)

### Chores

- Update stale issue and PR settings to 120 days
  ([`e9d381a`](https://github.com/bec-project/bec_widgets/commit/e9d381a18a425727216f035ecccdad25f3189608))

### Documentation

- Readme rewritten
  ([`44b1dbf`](https://github.com/bec-project/bec_widgets/commit/44b1dbf911f43dbde4286e2ea541c480f7b834be))

### Features

- **plot_base**: Invert x/y axis
  ([`b10efc0`](https://github.com/bec-project/bec_widgets/commit/b10efc0f400fe36f7cb0d5998214d50943934d7b))

### Refactoring

- **plot_base**: Consolidated user access for the PlotBase
  ([`d5e6f09`](https://github.com/bec-project/bec_widgets/commit/d5e6f095fe60223972235acd3ea68389aa7a1a14))


## v2.43.0 (2025-10-30)

### Features

- Add pdf viewer widget
  ([`13a9175`](https://github.com/bec-project/bec_widgets/commit/13a9175ba5f5e1e2404d7302404d9511872aafc7))


## v2.42.1 (2025-10-28)

### Bug Fixes

- **rpc_server**: Raise window, even if minimized
  ([`6bc1c3c`](https://github.com/bec-project/bec_widgets/commit/6bc1c3c5f1b3e57ab8e8aeabcc1c0a52a56bbf0a))


## v2.42.0 (2025-10-21)

### Features

- **image_roi**: Enhance get_coordinates to include rectangle center and dimensions
  ([`96664c3`](https://github.com/bec-project/bec_widgets/commit/96664c3923737df0b09aa8f35df388f9fd630b55))

- **positioner_box_2d**: Added properties to enable/disable vertical and horizontal controls
  ([`1e19092`](https://github.com/bec-project/bec_widgets/commit/1e190923196f8b28c92dfdd83b9ce90873dd792d))


## v2.41.1 (2025-10-15)

### Bug Fixes

- **dependencies**: Bec lib versions fixed
  ([`3941050`](https://github.com/bec-project/bec_widgets/commit/3941050883a791f800ab7178af2435ac14f837b6))


## v2.41.0 (2025-10-15)

### Bug Fixes

- **image_roi**: Delete button added to compact version
  ([`ef27de4`](https://github.com/bec-project/bec_widgets/commit/ef27de40ceee8375d95a0f3a8e451b7d05d0ae2c))

- **image_roi**: Rois can be removed with right click context menu
  ([`37df95e`](https://github.com/bec-project/bec_widgets/commit/37df95ead8d6a07a6c5794a97a486d9f380004cc))

### Build System

- **bec_lib**: Version bump to 3.69.3
  ([`28ac9c5`](https://github.com/bec-project/bec_widgets/commit/28ac9c5cc369bdfa712c70c45591243631c65066))

### Features

- **image_roi_tree**: Compact mode added
  ([`c87a6cf`](https://github.com/bec-project/bec_widgets/commit/c87a6cfce9c36588b32f5279e63072bc2646c36f))

### Refactoring

- **serializer**: Upgrade to new serializer interface
  ([`3d807ea`](https://github.com/bec-project/bec_widgets/commit/3d807eaa63980fd2bb11661696c4d8548fffde8c))

### Testing

- **deviceconfig-form-update**: Add onFailure default to test
  ([`1dd20d5`](https://github.com/bec-project/bec_widgets/commit/1dd20d5986485f3bfe7ee02596ca23027ec4b756))


## v2.40.0 (2025-10-08)

### Bug Fixes

- **curve_tree**: Fetching scan numbers directly from the bec client
  ([`8111a4a`](https://github.com/bec-project/bec_widgets/commit/8111a4a21b7c1bd75316e9a1f1166b88ea52326d))

- **curve_tree**: Safeguard fetching scan numbers from BEC client
  ([`df8065e`](https://github.com/bec-project/bec_widgets/commit/df8065ea4000b24235520756515aa18f812bb390))

- **curve_tree**: Scans are always fetched by scan ids
  ([`20a59af`](https://github.com/bec-project/bec_widgets/commit/20a59af648a9808057df2226a3a3c12893cc5059))

- **waveform**: Cleanup of scan_history dialog if not closed manually before widget
  ([`d681ba5`](https://github.com/bec-project/bec_widgets/commit/d681ba538be9ccec45a1ebd412cbc33c8c7c0ae2))

- **waveform**: Fetching scan number is not done from list but from .get_by_scan_number
  ([`962ab77`](https://github.com/bec-project/bec_widgets/commit/962ab774e6afc73a321a5680e2862d9e41812888))

- **waveform**: If scan id and scan number is provided, the scan is fetched from the scan id
  ([`e59f27a`](https://github.com/bec-project/bec_widgets/commit/e59f27a22de490768c814c80642a7a91bebfef5b))

- **waveform**: Safeguard added to the fetching history data
  ([`540cfc3`](https://github.com/bec-project/bec_widgets/commit/540cfc37be65afcf721773564adc85de681a9d07))

- **waveform**: Safeguard for _scan_history_closed
  ([`2bf4896`](https://github.com/bec-project/bec_widgets/commit/2bf489600e96bb5b47d89bed261614f62c970ca9))

- **waveform**: Safeguard for if scan_item is a list
  ([`7e88a00`](https://github.com/bec-project/bec_widgets/commit/7e88a002b6ca40fc85fde993282b8706f140d9aa))

- **waveform**: Update x suffix label with x property change, do not wait for next update cycle
  ([`d19001c`](https://github.com/bec-project/bec_widgets/commit/d19001c94e652c0c3e18f8d7903fd1ccff1111cd))

- **waveform**: X_data checked with is scalar instead of len()
  ([`db7dd4f`](https://github.com/bec-project/bec_widgets/commit/db7dd4f8d4b1210e65c852f6193fc8cf0f4809a5))

### Build System

- **bec_lib**: Bec_lib dependency raised to 3.68
  ([`2f3dc2c`](https://github.com/bec-project/bec_widgets/commit/2f3dc2ce6b7133fc5582bd6996a674590cf1002d))

### Chores

- Add dependabot config
  ([`f25f865`](https://github.com/bec-project/bec_widgets/commit/f25f86522f0a2e9dd24ca862ea8de89873951f83))

### Features

- **waveform**: New type of curve - history curve
  ([`f083dff`](https://github.com/bec-project/bec_widgets/commit/f083dff6128c6256443b49f54ab12b54f1b90d66))

### Refactoring

- **test_waveform**: Test waveform renamed
  ([`2f798be`](https://github.com/bec-project/bec_widgets/commit/2f798be7b0d43d304ccbd0e992a9d62f1aa1dd5f))

- **waveform**: Separate method to fetch scan item from history
  ([`4be7058`](https://github.com/bec-project/bec_widgets/commit/4be70580a60293204b135c6ea77978f1dcf8aa5f))

### Testing

- **conftest**: Suppress_message_box for error popups fixture autouse True
  ([`0844a9e`](https://github.com/bec-project/bec_widgets/commit/0844a9e11975a34780b1dc413f5145517d1a1a22))

- **plotting_framework_e2e**: Fetching history curve
  ([`a006f95`](https://github.com/bec-project/bec_widgets/commit/a006f95f211ad115019967e365a6627d9678a1e3))

- **waveform,curve_tree**: Test extended to cover history curve behaviour
  ([`5a5d323`](https://github.com/bec-project/bec_widgets/commit/5a5d32312b08e1edeb69243daddfaaa9bac22273))


## v2.39.1 (2025-10-07)

### Bug Fixes

- Explicitly pass the cached readout flag
  ([`50696bc`](https://github.com/bec-project/bec_widgets/commit/50696bce4ce14c61b4bdda8c6fb40967972e6b23))


## v2.39.0 (2025-09-24)

### Bug Fixes

- **rpc**: Fix hide/show
  ([`975404f`](https://github.com/bec-project/bec_widgets/commit/975404f483ddae041d9f4d819f39c53cec191439))

### Features

- **rpc_base**: Windows can be raised to front from CLI
  ([`565c0bd`](https://github.com/bec-project/bec_widgets/commit/565c0bd1e7f4684d8401b6a2827c35422b1125c4))


## v2.38.4 (2025-09-23)

### Bug Fixes

- **image**: Add support for specifying preview signals through cli
  ([`108ddae`](https://github.com/bec-project/bec_widgets/commit/108ddae6ca3501a57b499c7080a36cf41a653074))


## v2.38.3 (2025-09-23)

### Bug Fixes

- **connector**: Only flush pending events
  ([`475ca9f`](https://github.com/bec-project/bec_widgets/commit/475ca9f2d81bcc2bb0c7b104c0712b13d6616c08))

- **ringprogressbar**: Fix client signature
  ([`65bc5f5`](https://github.com/bec-project/bec_widgets/commit/65bc5f5421077da70ef5068d51e36119e1055955))

- **ringprogressbar**: Various fixes and improvements
  ([`bbb5fc6`](https://github.com/bec-project/bec_widgets/commit/bbb5fc6ce17248a948c6fd4a7652d17d64a79d2a))

### Chores

- Deprecate 3.10, add 3.13
  ([`3e33934`](https://github.com/bec-project/bec_widgets/commit/3e339348dd3d0a3b12522312132fca139dc22835))

### Testing

- **ringprogressbar**: Extend e2e test
  ([`b1b6c5e`](https://github.com/bec-project/bec_widgets/commit/b1b6c5e6a5dd81965baa5c742e9bdae8cdb4f09b))


## v2.38.2 (2025-09-11)

### Bug Fixes

- **crosshair**: Ignore fetching data and markers from invisible items
  ([`72b6f74`](https://github.com/bec-project/bec_widgets/commit/72b6f74252e1f36339945c549049b166cccf3561))

- **plot_base**: Crosshair items are excluded from visible curves and from auto_range
  ([`4dc4ede`](https://github.com/bec-project/bec_widgets/commit/4dc4ede1d251d081e5bcf3d37fcc784982c9258e))

- **plot_base**: Visible items injected into plot item
  ([`b703b37`](https://github.com/bec-project/bec_widgets/commit/b703b37bbdbf97182b58ac4c69c1384fa78d0c12))

- **waveform**: Changing curve visibility refresh markers
  ([`556832f`](https://github.com/bec-project/bec_widgets/commit/556832fd48bcb16b95df8cf91417d7045bbca2a3))

### Continuous Integration

- Fix stale issues job permissions; add workflow dispatch option
  ([`fe67a4f`](https://github.com/bec-project/bec_widgets/commit/fe67a4f325cbd41f13102e5698d86ed9e90b048e))

### Documentation

- Move to autoapi
  ([`18ef35f`](https://github.com/bec-project/bec_widgets/commit/18ef35f22a1b7496b13f833e63a4f3875e1497e3))

### Testing

- **crosshair**: Visibility test added with plotbase fixture
  ([`3a2ec9f`](https://github.com/bec-project/bec_widgets/commit/3a2ec9f1b74c4bb5f239940b874576a877ce45c0))


## v2.38.1 (2025-08-22)

### Bug Fixes

- Move thefuzz dependency to prod
  ([`ad7cdc6`](https://github.com/bec-project/bec_widgets/commit/ad7cdc60dd6da6c5291f8b42932aacb12aa671a6))


## v2.38.0 (2025-08-19)

### Features

- **device_manager**: Devicemanager view of config session
  ([`6e05157`](https://github.com/bec-project/bec_widgets/commit/6e05157abb61ec569eec10ff7295c28cb6a2ec45))


## v2.37.0 (2025-08-19)

### Features

- Add explorer widget
  ([`1bec9bd`](https://github.com/bec-project/bec_widgets/commit/1bec9bd9b2238ed484e8d25e691326efe5730f6b))


## v2.36.0 (2025-08-18)

### Features

- **scan control**: Add support for literals
  ([`f2e5a85`](https://github.com/bec-project/bec_widgets/commit/f2e5a85e616aa76d4b7ad3b3c76a24ba114ebdd1))


## v2.35.0 (2025-08-14)

### Build System

- Pyside6 upgraded to 6.9.0
  ([`44ba720`](https://github.com/bec-project/bec_widgets/commit/44ba7201b4914d63281bbed5e62d07e5c240595a))

### Features

- **property_manager**: Property manager widget
  ([`926d722`](https://github.com/bec-project/bec_widgets/commit/926d7229559d189d382fe034b3afbc544e709efa))


## v2.34.0 (2025-08-07)

### Bug Fixes

- Plugin widget import machinery
  ([`9de5484`](https://github.com/bec-project/bec_widgets/commit/9de548446b9975c0f692757c66ffa07b9a849f15))

- lazy import client so plugin widgets can import BECWidgets which use it indirectly - exclude
  classes originating from bec_widgets core from plugin discovery - better errors

- Use better source for plugin repo name
  ([`f4af6eb`](https://github.com/bec-project/bec_widgets/commit/f4af6ebc5fabf5b62ec87b580476d93d52690b08))

### Features

- Autoformat compiled file and add docs
  ([`a923f12`](https://github.com/bec-project/bec_widgets/commit/a923f12c974192909222fcada9eca97325866d74))

- **plugin manager**: Add cli commands
  ([`49ac7de`](https://github.com/bec-project/bec_widgets/commit/49ac7decf7d4cf461e6437f7285dc6967ee36d96))


## v2.33.3 (2025-07-31)

### Bug Fixes

- **scan-history-view**: Account for async loading of scan history
  ([`6df1d0c`](https://github.com/bec-project/bec_widgets/commit/6df1d0c31fb58c25b01e95e2247277ff2dd5d00e))

### Refactoring

- Improve scan history performance on loading full scan lists
  ([`a5adf3a`](https://github.com/bec-project/bec_widgets/commit/a5adf3a97d9ff05cef833445c1e6cd8f35a9a2fa))

- Make ids a set, cleanup
  ([`c1f62ad`](https://github.com/bec-project/bec_widgets/commit/c1f62ad6cb00d9b392a8e0b6247f5260dfb37256))

- Use client callback for scan history reload
  ([`d22a331`](https://github.com/bec-project/bec_widgets/commit/d22a3317baeccfcc4e074dcef4e3912301d210c5))

- **scan-history**: Add spinner for loading time of history
  ([`50c84a7`](https://github.com/bec-project/bec_widgets/commit/50c84a766a2b021768fb2c0e8ee00b8e5f058ba7))

- **scan-history**: Fix insert logic; cleanup
  ([`946752a`](https://github.com/bec-project/bec_widgets/commit/946752a4b05804c2f59cb5c21e4c1d11709a7d44))


## v2.33.2 (2025-07-31)

### Bug Fixes

- Delete choice dialog on close
  ([`23413cf`](https://github.com/bec-project/bec_widgets/commit/23413cffabe721e35bb5bb726ec34d74dc4ffe05))

- Display short lists in SignalDisplay
  ([`4bbb8fa`](https://github.com/bec-project/bec_widgets/commit/4bbb8fa519e8a90eebfcfa34e157493c9baa7880))

- Don't warn on empty DeviceEdit init
  ([`f18eeb9`](https://github.com/bec-project/bec_widgets/commit/f18eeb9c5dccbd9348b6ee6d1477a8b7925d40fc))

- Remove config, directly set device+signal
  ([`32ce8e2`](https://github.com/bec-project/bec_widgets/commit/32ce8e2818ceacda87e48399e3ed4df0cabb2335))


## v2.33.1 (2025-07-31)

### Bug Fixes

- **cli**: Ensure guis are not started twice
  ([`cd81e7f`](https://github.com/bec-project/bec_widgets/commit/cd81e7f9ba40be23f6b930d250f743276720b277))


## v2.33.0 (2025-07-29)

### Bug Fixes

- **monaco**: Forward text changed signal
  ([`a51ef04`](https://github.com/bec-project/bec_widgets/commit/a51ef04cdf0ac8abdb7008d78b13c75b86ce9e06))

### Build System

- Update bec and qtmonaco min dependencies
  ([`5f925ba`](https://github.com/bec-project/bec_widgets/commit/5f925ba4e3840219e4473d6346ece6746076f718))

### Features

- **monaco**: Add insert, delete and lsp header
  ([`fc68d2c`](https://github.com/bec-project/bec_widgets/commit/fc68d2cf2d6b161d8e3b9fc9daf6185d9197deba))

- **monaco**: Add vim mode
  ([`627b49b`](https://github.com/bec-project/bec_widgets/commit/627b49b33a30e45b2bfecb57f090eecfa31af09d))

- **web console**: Add set_readonly method
  ([`c2e1642`](https://github.com/bec-project/bec_widgets/commit/c2e16429c91de7cc0e672ba36224e9031c1c4234))

- **web console**: Add signal to indicate when the js backend is initialized
  ([`2b9fe6c`](https://github.com/bec-project/bec_widgets/commit/2b9fe6c9590c8d18b7542307273176e118828681))

### Testing

- **web console**: Add tests for the web console
  ([`40f4bce`](https://github.com/bec-project/bec_widgets/commit/40f4bce2854bcf333ce261229bd1703b80ced538))


## v2.32.0 (2025-07-29)

### Features

- **dock area**: Add screenshot toolbar action
  ([`fd5af01`](https://github.com/bec-project/bec_widgets/commit/fd5af0184279400ca6d8e5d2042f31be88d180f3))

- **rpc_timeout**: Add decorator to override the rpc timeout
  ([`8a214c8`](https://github.com/bec-project/bec_widgets/commit/8a214c897899d0d94d5f262591a001c127d1b155))


## v2.31.3 (2025-07-29)

### Bug Fixes

- **waveform**: Fallback mechanism for auto mode to use index if scan_report_devices are not
  available
  ([`6bf84ae`](https://github.com/bec-project/bec_widgets/commit/6bf84aea2508ff01fe201c045ec055684da88593))


## v2.31.2 (2025-07-29)

### Bug Fixes

- **bec widgets**: Always call cleanup of child widgets on cleanup
  ([`bf86a03`](https://github.com/bec-project/bec_widgets/commit/bf86a030a08b325a08e031ff71d0716a2f2f122b))


## v2.31.1 (2025-07-29)

### Bug Fixes

- **image_base**: Fix cleanup of uninitialized image layer
  ([`c1bdc50`](https://github.com/bec-project/bec_widgets/commit/c1bdc506e8099f178acdccbe0e1109deeeaaca38))


## v2.31.0 (2025-07-29)

### Bug Fixes

- **bec_main_window**: Main window have unified status bar on macOS
  ([`1d0490f`](https://github.com/bec-project/bec_widgets/commit/1d0490fff428d51f2cdb7d35a954a7cd62cbb65c))

- **color_button_native**: Removed BECWidget inheritance
  ([`e42ffd7`](https://github.com/bec-project/bec_widgets/commit/e42ffd7c015a026d8e0967ac6b5866cbbea7bfed))

- **decimal_spinbox**: Removed BECWidget inheritance
  ([`2bd6d00`](https://github.com/bec-project/bec_widgets/commit/2bd6d0089955172134afb4d39939890026ed43f0))

- **launch_window**: Logic for custom main window apps adjusted
  ([`e090ac4`](https://github.com/bec-project/bec_widgets/commit/e090ac49b72fa15ebf1c09164ff3c6de577cb939))

- **plugin_utils**: Plugins can be created from QWidgets, no need for BECWidget base class for
  plugin creation
  ([`c2a918e`](https://github.com/bec-project/bec_widgets/commit/c2a918ef4b77ccd7fa43d1bc0b907d55a17a6c95))

- **scan_progressbar**: Added kwargs to init
  ([`7073e75`](https://github.com/bec-project/bec_widgets/commit/7073e75adf0eeb81f4f8e27eb99fc1b7a395c751))

- **utils**: Plugin template createWidget do not initialise widgets by default
  ([`728d4ef`](https://github.com/bec-project/bec_widgets/commit/728d4efd9646ffcecd7d1a2f70988a7d7c799124))

- **widgets**: Added missing __init__ files
  ([`6bbf512`](https://github.com/bec-project/bec_widgets/commit/6bbf5126cf586063ed08d6cd489d6a9af28eac35))

### Features

- **bec_main_window**: Plugin and rpc created
  ([`e4521d9`](https://github.com/bec-project/bec_widgets/commit/e4521d95286bbc598c3c05f357d247d950477b71))

### Refactoring

- **widgets**: All plugins regenerated
  ([`10cbb9a`](https://github.com/bec-project/bec_widgets/commit/10cbb9a05cb96a791448caff4ffc4115b76146d7))

### Testing

- **launch_window**: Mainwindow raise test removed, features is supported now
  ([`0854175`](https://github.com/bec-project/bec_widgets/commit/0854175acbda1d4de71358aec028539552a26448))


## v2.30.6 (2025-07-26)

### Bug Fixes

- **waveform**: Autorange is applied with 150ms delay after curve is added
  ([`61e5bde`](https://github.com/bec-project/bec_widgets/commit/61e5bde15f0e1ebe185ddbe81cd71ad581ae6009))


## v2.30.5 (2025-07-25)

### Bug Fixes

- **positioner-box**: Test to fix handling of none integer values for precision
  ([`b718b43`](https://github.com/bec-project/bec_widgets/commit/b718b438bacff6eb6cd6015f1a67dcf75c05dce4))

### Refactoring

- **positioner-box**: Cleanup, accept float precision
  ([`4d5df96`](https://github.com/bec-project/bec_widgets/commit/4d5df9608a9438b9f6d7508c323eb3772e53f37d))


## v2.30.4 (2025-07-25)

### Bug Fixes

- **cli**: Remove stderr from cli output when not using rpc
  ([`b4e0664`](https://github.com/bec-project/bec_widgets/commit/b4e0664011682cae9966aa2632210a6b60e11714))


## v2.30.3 (2025-07-23)

### Bug Fixes

- Cleanup subscriptions in device browser
  ([`0d81bdd`](https://github.com/bec-project/bec_widgets/commit/0d81bdd4ddb4ec474a414b107cbc7fc865253934))


## v2.30.2 (2025-07-23)

### Bug Fixes

- Factor out device name function and add test
  ([`8eb8225`](https://github.com/bec-project/bec_widgets/commit/8eb8225a7f56014d6093aa142b3a5d071837982e))

- **rpc_base**: Rpc_call wrapper passes full_name for Devices indeed of name
  ([`491d044`](https://github.com/bec-project/bec_widgets/commit/491d04467c8ce4e116d61e614895d1dcc6b4b201))

### Testing

- **test_plotting_framework_e2e**: Added test for waveform with passing device from dev container
  ([`3fd09fc`](https://github.com/bec-project/bec_widgets/commit/3fd09fceef2ffa7e7c3eee20176304bafb00d0db))


## v2.30.1 (2025-07-22)

### Bug Fixes

- Ignore KeyError in SignalLabel
  ([`608590c`](https://github.com/bec-project/bec_widgets/commit/608590c5421368d5bba0e4b0f5187d90cac323be))


## v2.30.0 (2025-07-22)

### Bug Fixes

- **device_browser**: Display signal for signals
  ([`3384ca0`](https://github.com/bec-project/bec_widgets/commit/3384ca02bdb5a2798ad3339ecf3e2ba7c121e28f))

- **device_signal_display**: Don't read omitted
  ([`b9af36a`](https://github.com/bec-project/bec_widgets/commit/b9af36a4f1c91e910d4fc738b17b90e92287a7e3))

- **signal_label**: Rewrite reading selection logic
  ([`cd17a4a`](https://github.com/bec-project/bec_widgets/commit/cd17a4aad905296eb0460ecc27e5920f5c2e8fe5))

- **signal_label**: Show all signals by default
  ([`22beadc`](https://github.com/bec-project/bec_widgets/commit/22beadcad061b328c986414f30fef57b64bad693))

- **signal_label**: Update signal from dialog correctly
  ([`959cedb`](https://github.com/bec-project/bec_widgets/commit/959cedbbd5a123eef5f3370287bf6476c48caab9))

- **signal_label**: Use read() instead of get() for init
  ([`f0dc992`](https://github.com/bec-project/bec_widgets/commit/f0dc99258607a5cc8af51686d01f7fd54ae2779f))

### Chores

- Update client.py
  ([`fd1f994`](https://github.com/bec-project/bec_widgets/commit/fd1f9941e046b7ae1e247dde39c20bcbc37ac189))

### Features

- **signal_label**: Property to display array data or not
  ([`ca4f975`](https://github.com/bec-project/bec_widgets/commit/ca4f97503bf06363e8e8a5d494a9857223da4104))


## v2.29.0 (2025-07-22)

### Features

- **notification_banner**: Notification centre for alarms implemented into BECMainWindow
  ([`cd9d22d`](https://github.com/bec-project/bec_widgets/commit/cd9d22d0b40d633af76cb1188b57feb7b6a5dbf2))

### Refactoring

- **notification_banner**: Becnotificationbroker done as singleton to sync all windows in the
  session
  ([`7cda2ed`](https://github.com/bec-project/bec_widgets/commit/7cda2ed846d3c27799f4f15f6c5c667631b1ca55))


## v2.28.0 (2025-07-21)

### Features

- Disable editing while scan active
  ([`1397655`](https://github.com/bec-project/bec_widgets/commit/13976557fbdb71a1161029521d81a655d25dd134))

- Remove and readd device for config changes
  ([`8489ef4`](https://github.com/bec-project/bec_widgets/commit/8489ef4a69d69b39648b1a9270012f14f95c6121))

- Save and load config from devicebrowser
  ([`7f0098f`](https://github.com/bec-project/bec_widgets/commit/7f0098f1533d419cc75801c4d6cbea485c7bbf94))


## v2.27.1 (2025-07-17)

### Bug Fixes

- **image_roi_tree**: Rois signals are disconnected when roi tree widget is closed
  ([`00e3713`](https://github.com/bec-project/bec_widgets/commit/00e3713181916a432e4e9dec8a0d80205914cf77))


## v2.27.0 (2025-07-17)

### Features

- Add monaco editor
  ([`2373c7e`](https://github.com/bec-project/bec_widgets/commit/2373c7e996566a5b84c5a50e1c3e69de885713db))


## v2.26.0 (2025-07-17)

### Bug Fixes

- **config label**: Reset offset when toggling the label action
  ([`b8ae7b2`](https://github.com/bec-project/bec_widgets/commit/b8ae7b2e96071b6dc59dae7ffa72bbedc6aaea23))

- **performance_bundle**: Fix performance bundle cleanup
  ([`23674cc`](https://github.com/bec-project/bec_widgets/commit/23674ccf592a2caa0b57ae64ad1499c270b7d469))

### Features

- **device combobox**: Add option to insert an empty element
  ([`debd347`](https://github.com/bec-project/bec_widgets/commit/debd347b64a3d2ca07ddcd5ef3a3394d1ffb67e3))

- **heatmap**: Add interpolation and oversampling UI components
  ([`1d8069e`](https://github.com/bec-project/bec_widgets/commit/1d8069e391412e3096a3c1e7181398dd4e609650))

### Refactoring

- **image_base**: Cleanup
  ([`46a9178`](https://github.com/bec-project/bec_widgets/commit/46a91784d237137128965ad585e38085e931e5d4))

### Testing

- **history**: Add history message helper methods to conftest
  ([`44cc061`](https://github.com/bec-project/bec_widgets/commit/44cc06137ccfbc087bdd3005156ff28effe05f23))


## v2.25.0 (2025-07-17)

### Bug Fixes

- **bec-progressbar**: Add flag for theme update
  ([`694a6c4`](https://github.com/bec-project/bec_widgets/commit/694a6c49608b68e25dc0c76b58855b96f3f0ef0b))

### Continuous Integration

- **bec**: Add child_repos test for bec (unit and e2e tests)
  ([`a9c8995`](https://github.com/bec-project/bec_widgets/commit/a9c8995ac0b39f6bc327887f43f7d4d6e6e89db2))

- **plugin**: Add plugin repository test to BW ci
  ([`2b06e34`](https://github.com/bec-project/bec_widgets/commit/2b06e34ecff8c0a92a2b235f375e837729736b2a))

### Features

- **scan-history-browser**: Add history browser and history metadata viewer
  ([`9caae4c`](https://github.com/bec-project/bec_widgets/commit/9caae4cf40d3876175b827abb735ae227ae0bcea))

### Refactoring

- Add additional components for history metadata, device view and popup ui
  ([`cf97cc1`](https://github.com/bec-project/bec_widgets/commit/cf97cc1805e16073c7849d1f9375e2ebd2176b70))

- Cleanup, add compact popup view for scan_history_browser and update tests
  ([`25b2737`](https://github.com/bec-project/bec_widgets/commit/25b2737aacfaa45f255afb6ebf467d5781165a8e))


## v2.24.1 (2025-07-15)

### Bug Fixes

- Update signal label for device_edit changes
  ([`bde5238`](https://github.com/bec-project/bec_widgets/commit/bde523806fdb6ab224b485f65b615f89dfe20b7b))


## v2.24.0 (2025-07-15)

### Bug Fixes

- Hide validity LED, show message as tooltip
  ([`530797a`](https://github.com/bec-project/bec_widgets/commit/530797a5568957dde9f47f417310f5c4d2493906))

- Validate some config data
  ([`c660e51`](https://github.com/bec-project/bec_widgets/commit/c660e5141f191a782c224ee1b83536793639eecb))

- **device_browser**: Un-nest exception
  ([`8b2d605`](https://github.com/bec-project/bec_widgets/commit/8b2d6052e808f8b4063e5f45c40e4460524f044e))

### Documentation

- Docstring for config dialog
  ([`1925e6a`](https://github.com/bec-project/bec_widgets/commit/1925e6ac7f98875eb5980637ae3293e22b459e28))

### Features

- (#495) add devices through browser
  ([`170be0c`](https://github.com/bec-project/bec_widgets/commit/170be0c7d3bb1f6e5f2305958909ef68cd987fbd))

- **#495**: Add validation against existing device names
  ([`900153b`](https://github.com/bec-project/bec_widgets/commit/900153bc0b8cec7bad82e23b3772c66e84900a17))

- **device_browser**: Connect update to item refresh
  ([`130cc24`](https://github.com/bec-project/bec_widgets/commit/130cc24b351684358558ab81c0111f10f9abb11f))

- **device_browser**: Device deletion from config
  ([`8dc7265`](https://github.com/bec-project/bec_widgets/commit/8dc72656ef46ae7be886f9da59beb768f5381b4f))


## v2.23.0 (2025-07-11)

### Features

- **widget_finder**: Widget to fetch any other widget by class from currently running app
  ([`a9fce17`](https://github.com/bec-project/bec_widgets/commit/a9fce175b720ad85a5cefcab99d79fbcb971ff4a))

- **widget_io**: Utility function to find widget in the app by class
  ([`783d042`](https://github.com/bec-project/bec_widgets/commit/783d042e8c469774fc8407921462a99c96f6d408))


## v2.22.2 (2025-07-11)

### Bug Fixes

- **plot_base**: Autorange takes into account only visible curves
  ([`7643986`](https://github.com/bec-project/bec_widgets/commit/76439866c1fd09cb7d9d48dfccdc7b1943bfbc0f))


## v2.22.1 (2025-07-11)

### Bug Fixes

- **crosshair**: Crosshair mouse_moved can be set manually
  ([`63a8da6`](https://github.com/bec-project/bec_widgets/commit/63a8da680d263a50102aacf463ec6f6252562f9d))

- **heatmap**: Fix pixel size calculation for arbitrary shapes
  ([`6c49425`](https://github.com/bec-project/bec_widgets/commit/6c494258f82059a2472f43bb8287390ce1aba704))


## v2.22.0 (2025-07-10)

### Bug Fixes

- **crosshair**: Add slot to reset mouse markers
  ([`adaad4f`](https://github.com/bec-project/bec_widgets/commit/adaad4f4d5ebf775a337e23a944ba9eb289d01a0))

- **crosshair**: Fix crosshair support for transformations
  ([`3ba0fc4`](https://github.com/bec-project/bec_widgets/commit/3ba0fc4b442e5926f27a13f09d628c30987f2cf8))

- **image**: Reset crosshair on new scan
  ([`e594de3`](https://github.com/bec-project/bec_widgets/commit/e594de3ca39970f91f5842693eeb1fac393eaa34))

- **image item**: Fix processor for nans in images
  ([`39c316d`](https://github.com/bec-project/bec_widgets/commit/39c316d6eadfdfbd483661b67720a7e224a46712))

- **image_base**: Move cbar init to image base
  ([`8929778`](https://github.com/bec-project/bec_widgets/commit/8929778f073c40a9eabba7eda2415fc9af1072bb))

- **image_processor**: Support for nans in nd arrays
  ([`a6fc799`](https://github.com/bec-project/bec_widgets/commit/a6fc7993a3d22cfd086310c8e6dad3f9f3d1e9fe))

### Features

- Add heatmap widget
  ([`0c76b0c`](https://github.com/bec-project/bec_widgets/commit/0c76b0c49598d1456aab266b483de327788028fd))

- **image_item**: Add support for qtransform
  ([`324a5bd`](https://github.com/bec-project/bec_widgets/commit/324a5bd3d9ed278495c6ba62453b02061900ae32))


## v2.21.4 (2025-07-08)

### Bug Fixes

- **image_roi_tree**: Changing color dialog from ColorButtonNative is open once
  ([`244bca4`](https://github.com/bec-project/bec_widgets/commit/244bca4e1ec7c00109534b9f503ff2eb125c1ffe))


## v2.21.3 (2025-07-03)

### Bug Fixes

- **connector**: Remove safeslot for now
  ([`25f28c4`](https://github.com/bec-project/bec_widgets/commit/25f28c47e32af1be7778803dc27d8c2a367172ed))

### Refactoring

- **toolbar**: Split toolbar into components, bundles and connections
  ([`db720e8`](https://github.com/bec-project/bec_widgets/commit/db720e8fa46bb2fb10c73afa1b4f039cd256d68b))


## v2.21.2 (2025-06-30)

### Bug Fixes

- **waveform**: Fix waveform categorisation for aborted scans
  ([`09c5a44`](https://github.com/bec-project/bec_widgets/commit/09c5a443aac675f02fa1e38179deb9863af152e2))

### Testing

- Assert config for equality, not identity
  ([`3f5ab14`](https://github.com/bec-project/bec_widgets/commit/3f5ab142a3cb5446261c4faebdc7b13f10ef4a80))


## v2.21.1 (2025-06-29)

### Bug Fixes

- **sbb monitor**: Add missing pyproject file
  ([`371bc48`](https://github.com/bec-project/bec_widgets/commit/371bc485d060404433082c9e3e00780961ce6ae3))


## v2.21.0 (2025-06-28)

### Features

- **sbb monitor**: Add sbb monitor widget
  ([`3d59c25`](https://github.com/bec-project/bec_widgets/commit/3d59c25aa93590a62ab4d31a4ab08589402bf407))


## v2.20.1 (2025-06-28)

### Bug Fixes

- **signal input base**: Unregister callback to avoid accessing deleted qt objects
  ([`7ba8863`](https://github.com/bec-project/bec_widgets/commit/7ba8863d6a0c21f772e4ef8a5d4180c2a7ab49cb))


## v2.20.0 (2025-06-26)

### Bug Fixes

- **curve_settings**: Larger minimalWidth for the x device combobox selection
  ([`48a0e58`](https://github.com/bec-project/bec_widgets/commit/48a0e5831feccd30f24218821bbc9d73f8c47933))

### Features

- **waveform**: Move x axis selection to a combobox
  ([`d10328c`](https://github.com/bec-project/bec_widgets/commit/d10328cb5c775a9b7b40ed4e9f2889e63eb039ff))

### Refactoring

- **curve settings**: Move signal logic to SignalCombobox
  ([`e841468`](https://github.com/bec-project/bec_widgets/commit/e84146889210165de1c4e63eb20b39f30cc5c623))

### Testing

- **curve settings**: Add curve tree elements to the dialog test
  ([`1e9dd4c`](https://github.com/bec-project/bec_widgets/commit/1e9dd4cd2561d37bdda1cd86b511295c259b2831))


## v2.19.4 (2025-06-26)

### Bug Fixes

- **curve tree**: Remove manual interception of the close event; call parent cleanup
  ([`bc3085a`](https://github.com/bec-project/bec_widgets/commit/bc3085ab8cb6688da358df4a7c07fc213a99f2df))

- **waveform**: Curve tree elements must clean up signal combobox
  ([`9cba696`](https://github.com/bec-project/bec_widgets/commit/9cba696afd3300a76678dfdc4226604696cc3696))


## v2.19.3 (2025-06-25)

### Bug Fixes

- **scan_control**: Safeguard against empty history; reversed history to fetch the newest scan
  ([`29a26b1`](https://github.com/bec-project/bec_widgets/commit/29a26b19f9ab829b0d877c3233613a0936db0a12))


## v2.19.2 (2025-06-23)

### Bug Fixes

- **scan_control**: Scan parameters fetched from the scan_history, fix #707
  ([`4456297`](https://github.com/bec-project/bec_widgets/commit/4456297beb940b147882f96caee6fb19aaf93c73))

### Build System

- Bec_lib 3.44 required
  ([`9f3dcc3`](https://github.com/bec-project/bec_widgets/commit/9f3dcc3ab30a2c238ffffa8d594735ccaf6f1ca4))

### Refactoring

- **scan_control**: Request_last_executed_scan_parameters logic adjusted
  ([`57f75bd`](https://github.com/bec-project/bec_widgets/commit/57f75bd4d506ca4d8dc982f3051d0d4c29b0d41c))


## v2.19.1 (2025-06-23)

### Bug Fixes

- **launch_window**: Number of remaining connections extended to 4
  ([`7484f51`](https://github.com/bec-project/bec_widgets/commit/7484f5160c8c6d632fd27996035ff6c0dda2e657))


## v2.19.0 (2025-06-23)

### Bug Fixes

- **ci**: Extend check for pyside import to tests
  ([`d5a40da`](https://github.com/bec-project/bec_widgets/commit/d5a40dabc74753acad05e3eb6b121499fc1e03d7))

### Features

- (#494) add signal display to device browser
  ([`f3da6e9`](https://github.com/bec-project/bec_widgets/commit/f3da6e959e0416827ee5d02e34e6ad0ecfc8e5e7))

- (#494) add tabbed layout for device item
  ([`3378051`](https://github.com/bec-project/bec_widgets/commit/337805125098c3e028a17b74ef6d9ae4b9ba3d6d))

- (#494) display device signals
  ([`3a10341`](https://github.com/bec-project/bec_widgets/commit/3a103410e7448256a56b59bb3276fee056ec42a0))


## v2.18.0 (2025-06-22)

### Bug Fixes

- Make settings dialog resizable
  ([`5a564a5`](https://github.com/bec-project/bec_widgets/commit/5a564a5f3f3229e6407ea52a59d3e63319dc214a))

- **curve settings**: Add initial size hint
  ([`a9708f6`](https://github.com/bec-project/bec_widgets/commit/a9708f6d8f15c42b142488da1e392a8f3179932a))

### Features

- **curve settings**: Add combobox selection for device and signal
  ([`eea5f7e`](https://github.com/bec-project/bec_widgets/commit/eea5f7ebbd2b477b3ed19c7efcc76390dd391f26))

- **device combobox**: Emit reset event if validation fails
  ([`4c2c0c5`](https://github.com/bec-project/bec_widgets/commit/4c2c0c5525d593d8ec7fd554336cb11adbe32de2))

- **FilterIO**: Add support for item data
  ([`8e8acd6`](https://github.com/bec-project/bec_widgets/commit/8e8acd672c0deb8dcd928886fb574452ac956de7))

- **signal combobox**: Add reset_selection slot
  ([`b51de1a`](https://github.com/bec-project/bec_widgets/commit/b51de1a00e4b17c44cab23e5097391c6fa8ea0e2))

### Refactoring

- **device input**: Refactor to SafeProperty and SafeSlot
  ([`6e2f2ce`](https://github.com/bec-project/bec_widgets/commit/6e2f2cea91ba3af33e9891532506f4b0b65b90c8))


## v2.17.0 (2025-06-22)

### Bug Fixes

- **bec_progressbar**: Layout and sizing adjustments
  ([`b02c870`](https://github.com/bec-project/bec_widgets/commit/b02c870dbfecb4bc6921ec4c915dac0e67beb9b4))

- **launch_window**: Number of remaining connections increase to 2 to include the ScanProgressBar
  ([`3bbb8da`](https://github.com/bec-project/bec_widgets/commit/3bbb8daa24348613f62bde667a446d37dcec8fb0))

- **main_window**: Labels and sizing of scan progress adopted
  ([`aca6efb`](https://github.com/bec-project/bec_widgets/commit/aca6efb567528eb3c68521a59b4f9903a5616c6f))

- **scan_progressbar**: Cleanup adjusted
  ([`e8ae972`](https://github.com/bec-project/bec_widgets/commit/e8ae9725fa86b7db52a147ca5a2acc62fa2ccf43))

- **scan_progressbar**: Mapping of bec progress states to the progressbar enums
  ([`88b42e4`](https://github.com/bec-project/bec_widgets/commit/88b42e49e30a0aa0edc2de4d970408f4be5bde6b))

### Build System

- Update min dependency of bec to 3.42.4
  ([`a4274ff`](https://github.com/bec-project/bec_widgets/commit/a4274ff8cd9f3e73a61b2eaf902c172c028d21b0))

### Features

- **main_window**: Added scan progress bar to BECMainWindow status bar
  ([`497e394`](https://github.com/bec-project/bec_widgets/commit/497e394deb5cfe36c8fc4f769fef26f109fd1c1f))

- **main_window**: Timer to show hide scan progress when it is relevant only
  ([`9ff1706`](https://github.com/bec-project/bec_widgets/commit/9ff170660edd9e03f99eccee60b5e20fc1cf5a8d))

- **progressbar**: Added padding as designer property
  ([`a451625`](https://github.com/bec-project/bec_widgets/commit/a451625a5ab804ca8259f9c9f83c4f9ebbea4a5b))

- **progressbar**: State setting and dynamic corner radius
  ([`d3a9e09`](https://github.com/bec-project/bec_widgets/commit/d3a9e0903a263d735ecab3a2ad9319c9d5e86092))

- **scan_progressbar**: Added oneline design for compact applications
  ([`d5ca7b8`](https://github.com/bec-project/bec_widgets/commit/d5ca7b84337cf60aa66f961d357ae66994f53c7a))

- **scan_progressbar**: Added progressbar with hooks to scan progress and device progress
  ([`c4b8538`](https://github.com/bec-project/bec_widgets/commit/c4b85381a41e4742567680864668ee83d498b1d1))

### Refactoring

- **progressbar**: Change slot / property to safeslot / safeproperty
  ([`92d0ffe`](https://github.com/bec-project/bec_widgets/commit/92d0ffee65babc718fafd60131d0a4f291e5ca2b))

### Testing

- **scan progress**: Add test for queue update logic
  ([`b2a46e2`](https://github.com/bec-project/bec_widgets/commit/b2a46e284d45e97dd9853d1a3c8e95de7e530267))

- **scan_progress**: Tests extended
  ([`6c04eac`](https://github.com/bec-project/bec_widgets/commit/6c04eac18c887526b333f58fc1118c3b4029abd8))


## v2.16.2 (2025-06-20)

### Bug Fixes

- **waveform**: Asyncsignal are handled with the same update mechanism as async readback
  ([`a3ffcef`](https://github.com/bec-project/bec_widgets/commit/a3ffcefe8085fa1a88d679f8ef6adfdff786492e))

### Testing

- **utils**: Dmmock can fetch get_bec_signals method
  ([`3146d98`](https://github.com/bec-project/bec_widgets/commit/3146d98c572ff2bb8ab77f71b75d9612e364ffe0))


## v2.16.1 (2025-06-20)

### Bug Fixes

- **scatter**: Fix tab order
  ([`235aabf`](https://github.com/bec-project/bec_widgets/commit/235aabf307ef0c01a51a5cd8be4eb53915ed360c))


## v2.16.0 (2025-06-17)

### Bug Fixes

- Adjust height of list widget
  ([`11131ef`](https://github.com/bec-project/bec_widgets/commit/11131ef14c7e8714a4eaf70256da9e5835d60810))

- Make website test robust
  ([`4d8c07c`](https://github.com/bec-project/bec_widgets/commit/4d8c07cdd142bab4c0d8224c43e66517a02da7c1))

- Parse config on submission and reload after
  ([`5e4c129`](https://github.com/bec-project/bec_widgets/commit/5e4c129af6ae6644e4bb94f4129c6770fd26542d))

- Pass on kwargs from PydanticModelForm
  ([`a55f561`](https://github.com/bec-project/bec_widgets/commit/a55f561971a9ce2295cd835cd5cb6ce436d6c693))

- Put waiting in thread
  ([`1a350c3`](https://github.com/bec-project/bec_widgets/commit/1a350c3b16da0d990afd53d14934040e5e063177))

- Reset dict table properly
  ([`5623547`](https://github.com/bec-project/bec_widgets/commit/5623547e926b86eeb5e2164fa6ec9e36b99b8f63))

- Scale dict widget height
  ([`dea2568`](https://github.com/bec-project/bec_widgets/commit/dea2568de370450ca871fe7bf3573eec9acf8122))

- Tidy up form widget formatting
  ([`8f4c8e4`](https://github.com/bec-project/bec_widgets/commit/8f4c8e45b3d4a15c67e36cd52d475c3117eca1d3))

### Features

- Add a widget to edit lists in forms
  ([`7fc85ba`](https://github.com/bec-project/bec_widgets/commit/7fc85bac7fff8555b73d28eefe9a538540d574b9))

- Add set form item
  ([`be73349`](https://github.com/bec-project/bec_widgets/commit/be73349c706582c144813f70dbc477372057de86))

- Allow editing device config from browser
  ([`886964b`](https://github.com/bec-project/bec_widgets/commit/886964bb54d2f3923fb6baf198652bb05cf28eb2))

- Generate combobox for literal str
  ([`138d4ca`](https://github.com/bec-project/bec_widgets/commit/138d4cabbd50e3c86ab18e9cdc25bbb5cdabc511))

### Performance Improvements

- Replace wait with waitUntil
  ([`d626caa`](https://github.com/bec-project/bec_widgets/commit/d626caae3dc71683134cc47073bc131eba4820f5))

### Refactoring

- Move device config form to module
  ([`9ce31c9`](https://github.com/bec-project/bec_widgets/commit/9ce31c9833ae38721b2246cdcac50f1154fba99d))

- Rename field widgets
  ([`b0d03c0`](https://github.com/bec-project/bec_widgets/commit/b0d03c0648cd365143dfed27d4755d6f5b9c7a45))

### Testing

- Add tests for config dialog
  ([`a9613a0`](https://github.com/bec-project/bec_widgets/commit/a9613a07b0cd9cd9455fd996d124c77218c9388f))


## v2.15.1 (2025-06-16)

### Bug Fixes

- **main_window**: Added expiration timer for scroll label for ClientInfoMessage
  ([`187bf49`](https://github.com/bec-project/bec_widgets/commit/187bf493a5b18299a10939901b9ed7e308435092))

- **scroll_label**: Updating label during scrolling is done imminently, regardless scrolling
  ([`1612933`](https://github.com/bec-project/bec_widgets/commit/1612933dd9689f2bf480ad81811c051201a9ff70))


## v2.15.0 (2025-06-15)

### Bug Fixes

- **main_window**: Central widget cleanup check to not remove None
  ([`644be62`](https://github.com/bec-project/bec_widgets/commit/644be621f20cf09037da763f6217df9d1e4642bc))

### Features

- **main_window**: Main window can display the messages from the send_client_info as a scrolling
  horizontal text; closes #700
  ([`0dec78a`](https://github.com/bec-project/bec_widgets/commit/0dec78afbaddbef98d20949d3a0ba4e0dc8529df))

### Refactoring

- **main_window**: App id is displayed as QLabel instead of message
  ([`57b9a57`](https://github.com/bec-project/bec_widgets/commit/57b9a57a631f267a8cb3622bf73035ffb15510e6))

### Testing

- **main_window**: Becmainwindow tests extended
  ([`30acc4c`](https://github.com/bec-project/bec_widgets/commit/30acc4c236bfbfed19f56512b264a52b4359e6c1))


## v2.14.0 (2025-06-13)

### Features

- **image_roi**: Added EllipticalROI
  ([`af8db0b`](https://github.com/bec-project/bec_widgets/commit/af8db0bede32dd10ad72671a8c2978ca884f4994))

### Refactoring

- **image_roi_tree**: Shape switch logic adjusted to reduce code repetition
  ([`f0d48a0`](https://github.com/bec-project/bec_widgets/commit/f0d48a05085bb8c628e516d4a976d776ee63c7c3))


## v2.13.2 (2025-06-13)

### Bug Fixes

- Allow sets in generated form types
  ([`32fd959`](https://github.com/bec-project/bec_widgets/commit/32fd959e675108265f35139b44d02ba966bd37e2))


## v2.13.1 (2025-06-12)

### Bug Fixes

- **main_window**: Event filter applied on QEvent.Type.StatusTip; closes #698
  ([`9f853b0`](https://github.com/bec-project/bec_widgets/commit/9f853b08640f0ffff9f5b59c6d5e0dd3e210d4f6))


## v2.13.0 (2025-06-10)

### Bug Fixes

- **roi**: Removed roi handle adding/removing inconsistencies
  ([`f904499`](https://github.com/bec-project/bec_widgets/commit/f9044996f6d62cdbb693149934b09625fb39fd55))

### Features

- **image_roi_tree**: Lock/unlock rois possible through the ROIPropertyTree
  ([`594185d`](https://github.com/bec-project/bec_widgets/commit/594185dde9c73991489f2154507f1c3d3822c5b4))

- **roi**: Rois can be lock to be not moved by mouse
  ([`46d7e3f`](https://github.com/bec-project/bec_widgets/commit/46d7e3f5170a5f8b444043bc49651921816f7003))


## v2.12.4 (2025-06-10)

### Bug Fixes

- **image_roi**: Coordinates are emitted correctly when handles are inverted; closes #672
  ([`9ef418b`](https://github.com/bec-project/bec_widgets/commit/9ef418bf5597d4be77adc3c0c88c1c1619c9aa2f))

### Continuous Integration

- Add stale issue job
  ([`b3ce680`](https://github.com/bec-project/bec_widgets/commit/b3ce68070d58cdd76559cbd7db04cdbcc6c1f075))


## v2.12.3 (2025-06-05)

### Bug Fixes

- **crosshair**: Use objectName instead of config for retrieving the monitor name
  ([`edfac87`](https://github.com/bec-project/bec_widgets/commit/edfac87868605b4b755f7732b2841673de53bc3f))

- **device_combobox**: Tuple entries of preview signals are checked in DeviceComboBoxes just for the
  relevant device
  ([`12f5233`](https://github.com/bec-project/bec_widgets/commit/12f523374586d55499f80baf56a50b6ef486cd43))

- **image**: Preview signals can be used in Image widget; update logic adjusted; closes #683
  ([`2711164`](https://github.com/bec-project/bec_widgets/commit/271116453d1ef5316b19457d04613b6ddc939cdb))

### Build System

- Update min dependency of bec to 3.38
  ([`3740ac8`](https://github.com/bec-project/bec_widgets/commit/3740ac8e325a489d59faca648896ffcea29e1a02))


## v2.12.2 (2025-06-05)

### Bug Fixes

- **waveform**: Safeguard for history data access, closes #571; removed return values "none"
  ([`8570538`](https://github.com/bec-project/bec_widgets/commit/85705383e4aff2f83f76d342db0a13380aeca42f))


## v2.12.1 (2025-06-05)

### Bug Fixes

- **crosshair**: Emitted name from crosshair 2D is objectName of image or its id
  ([`3e2544e`](https://github.com/bec-project/bec_widgets/commit/3e2544e52a84b30a5acb4a7874025fa359a3c58d))


## v2.12.0 (2025-06-04)

### Bug Fixes

- Exclude metadata from RPC
  ([`718116a`](https://github.com/bec-project/bec_widgets/commit/718116afc3a724658c4cd57b76e93249a66a9ebd))

- Grid formatting in TypedForm
  ([`5949121`](https://github.com/bec-project/bec_widgets/commit/594912136e2118de1a4de5213c2f668952f28a84))

- Make generate plugin robust to multiline init
  ([`a10e6f7`](https://github.com/bec-project/bec_widgets/commit/a10e6f7820309d590e832f2bca44ca1db8ef72a1))

instead of str.find, use multiline regex with whitespace

- **device browser**: Mocks and utils for tests
  ([`e0e26c2`](https://github.com/bec-project/bec_widgets/commit/e0e26c205bf930d680e01910f87489decc7fbcdb))

### Features

- (#493) add dict to dynamic form types
  ([`92d1d64`](https://github.com/bec-project/bec_widgets/commit/92d1d6435d6e8c05851804eb76605a4abeec01bb))

- (#493) add helpers to dynamic form widgets
  ([`a25c1a8`](https://github.com/bec-project/bec_widgets/commit/a25c1a8039078c92789b717b3f8a553c75814c33))

- (#493) device browser to display config
  ([`5188b38`](https://github.com/bec-project/bec_widgets/commit/5188b38c86f543d2abc742411b64fa127c6c0c16))

- Add clickable label util
  ([`2dda58f`](https://github.com/bec-project/bec_widgets/commit/2dda58f7d2adf1f41c6ce4fad02d55bd9aa200fa))


## v2.11.0 (2025-06-04)

### Bug Fixes

- **image item**: Propagate remove call to parent class
  ([`e211e4d`](https://github.com/bec-project/bec_widgets/commit/e211e4d7161cc4fc4b2f7cd18f058e070f5b4b7a))

- **image layer**: Add layer main if it does not exist
  ([`7eb2f54`](https://github.com/bec-project/bec_widgets/commit/7eb2f54e0ed556e0c30a4e14ded75e32dcf3d531))

- **image_item**: Do not disconnect the monitor from within the image item
  ([`4c0bd97`](https://github.com/bec-project/bec_widgets/commit/4c0bd977fc2b82680bbace763f5ffb19ed664f72))

### Features

- **image_layer**: Add default name for image layers
  ([`4a343b2`](https://github.com/bec-project/bec_widgets/commit/4a343b204112c53e593e9bb43642d21f268dfa85))

### Refactoring

- **image**: Disconnect when layer is removed
  ([`8a299a8`](https://github.com/bec-project/bec_widgets/commit/8a299a8268f3c21bbdc6629ad1f1f50a0aa0948b))

- **image**: Introduce image base and image layer; rename vrange to v_range
  ([`10f292d`](https://github.com/bec-project/bec_widgets/commit/10f292def9d1551bca0d8f63c0a94799c08ff507))

- **image**: Move image item creation to layer manager
  ([`c2b0c8c`](https://github.com/bec-project/bec_widgets/commit/c2b0c8c4336302ec4a7807c31b3f3b78a413c1aa))

- **image**: Removed access to image item config
  ([`99ecf6a`](https://github.com/bec-project/bec_widgets/commit/99ecf6a18f2e87d68f3de3abf56d97f7e6467912))

- **image_base**: Move default color map to image layer
  ([`92b89e7`](https://github.com/bec-project/bec_widgets/commit/92b89e72750fc0ab72ea51f865032133c49a7f18))

- **image_base**: Renamed layers to layer_manager and added public methods for accessing the layer
  manager
  ([`92dade0`](https://github.com/bec-project/bec_widgets/commit/92dade09508ff3940e0b5dc99917302d61b03bc8))

- **image_item**: Emit object name with removed signal
  ([`a4f3117`](https://github.com/bec-project/bec_widgets/commit/a4f311794132c6c24370cb2f5b5e0725b12587fd))

- **image_item**: Removed outdated image item config
  ([`3e789ca`](https://github.com/bec-project/bec_widgets/commit/3e789ca35b6d0cf2d8ae9677bc65b7f0ca4eabc7))

### Testing

- Improve error message for widgets that are not properly cleaned up
  ([`7c47505`](https://github.com/bec-project/bec_widgets/commit/7c47505c5a147885ca2e854e13c1eb3fddaf5489))


## v2.10.3 (2025-06-04)

### Bug Fixes

- **color_button_native**: Popup logic to choose color moved to ColorButtonNative
  ([`2d0ed94`](https://github.com/bec-project/bec_widgets/commit/2d0ed94f3feb38dfc9645f2c3b9d6a06b92637bb))


## v2.10.2 (2025-06-03)

### Bug Fixes

- Remove unnecessary PySide imports
  ([`1df6c19`](https://github.com/bec-project/bec_widgets/commit/1df6c1925b6ec88df8d7a1a5a79a5ddc6b1161b5))

### Continuous Integration

- Check for disallowed imports from PySide
  ([`6b939ac`](https://github.com/bec-project/bec_widgets/commit/6b939ac34d01cdbb0e8e32a0bd4e56cad032e75b))


## v2.10.1 (2025-06-02)

### Bug Fixes

- **console**: Qt console widget deleted
  ([`cd4e90a`](https://github.com/bec-project/bec_widgets/commit/cd4e90a79fcdbc96f4ec23db22375d05a48731db))

### Build System

- Pyte removed from dependencies
  ([`a64cf0d`](https://github.com/bec-project/bec_widgets/commit/a64cf0dd871c1419e02d3803c74cc45966baac19))


## v2.10.0 (2025-06-02)

### Bug Fixes

- **waveform**: Waveform only update async data when scan is currently running
  ([`f90150d`](https://github.com/bec-project/bec_widgets/commit/f90150d1c708331d4ee78f82ebf5ef23cd81fd17))

### Continuous Integration

- Add job logs to e2e test
  ([`d12bd9f`](https://github.com/bec-project/bec_widgets/commit/d12bd9fe1a010babc94dc86405d1b75a2b07534c))

- Fix artifact version
  ([`2b4454a`](https://github.com/bec-project/bec_widgets/commit/2b4454a291bc69399ddd08780c44e1339825fb36))

### Features

- **waveform**: Large async dataset warning popup
  ([`d0c1ac0`](https://github.com/bec-project/bec_widgets/commit/d0c1ac0cf5d421d14c9e050ccf5832cd30ca0764))


## v2.9.2 (2025-05-30)

### Bug Fixes

- Logpanel error cycle
  ([`d9dc60e`](https://github.com/bec-project/bec_widgets/commit/d9dc60ee9974e2e6e6005378cc17ef088a4ded2c))

- Move log panel to bec connector and add rate limiter
  ([`7322cd1`](https://github.com/bec-project/bec_widgets/commit/7322cd194fcf7f56d41c86ecbcd97a5d8bd60c3e))

- **log_panel**: Removed lambda callback method
  ([`9112616`](https://github.com/bec-project/bec_widgets/commit/91126168b62f3e1623521ceb205dd854287cfef7))


## v2.9.1 (2025-05-30)

### Bug Fixes

- Make registry update log message debug level
  ([`12f8c82`](https://github.com/bec-project/bec_widgets/commit/12f8c82eb59ed6a7273b57126efe340bf37b65cc))


## v2.9.0 (2025-05-30)

### Bug Fixes

- **DeviceSignalInput**: Improve robustness
  ([`91195ae`](https://github.com/bec-project/bec_widgets/commit/91195ae0fdf024daf2daaa4ea2963992b4e40e04))

use set for storing filter properties to allow multiple set to true or false

### Code Style

- Typing in bec_dispatcher
  ([`a6c5c21`](https://github.com/bec-project/bec_widgets/commit/a6c5c21afaa6dcf33ce71027e8730354ee34e3b4))

### Documentation

- Add usage docs for signal label widget
  ([`2b9919b`](https://github.com/bec-project/bec_widgets/commit/2b9919bb34a66708f4b910ffc17dc253e9b7f70d))

### Features

- (#569) add signal label widget
  ([`822e7d0`](https://github.com/bec-project/bec_widgets/commit/822e7d06ff7479d006ae99942fed5e2c836831ce))

add a widget which shows the current value of a signal from BEC. configurable with many properties
  in designer. intended for use mainly in static GUIs.


## v2.8.4 (2025-05-30)

### Bug Fixes

- **crosshair**: Label decimal precision is dynamically scaled with the plot zoom; API of all
  affected widgets adjusted; option added to PlotBase; closes #637
  ([`c8128fa`](https://github.com/bec-project/bec_widgets/commit/c8128faf79c43487921aada9dbf1869ef5bda93c))


## v2.8.3 (2025-05-30)

### Bug Fixes

- Guard plugin repo import in e2e test
  ([`bf172b8`](https://github.com/bec-project/bec_widgets/commit/bf172b8431ec207f39206d2a0446908f7186858a))

### Refactoring

- Store modules with widget search
  ([`b225a7c`](https://github.com/bec-project/bec_widgets/commit/b225a7cc90b55697211c28d9411b6f85c8077217))

### Testing

- **e2e**: Add tests involving plugin repo
  ([`05329ab`](https://github.com/bec-project/bec_widgets/commit/05329ab50fe10ffc3c19ef3eb408912bb9068de3))


## v2.8.2 (2025-05-27)

### Bug Fixes

- **image_roi**: Rois are invertible by default, fixes resizing bug when adding from ROI manager
  ([`0bdd4e8`](https://github.com/bec-project/bec_widgets/commit/0bdd4e86a24a61b5365febcb2fcbde0532117053))


## v2.8.1 (2025-05-27)

### Bug Fixes

- **launch_window**: Font and tile size fixed across OSs, closes #607
  ([`ada0977`](https://github.com/bec-project/bec_widgets/commit/ada0977a1b50e750c2e2c848ce9b80895e0e524a))


## v2.8.0 (2025-05-26)

### Bug Fixes

- **ImageProcessing**: Use target widget as parent
  ([`d8547c7`](https://github.com/bec-project/bec_widgets/commit/d8547c7a56cea72dd41a2020c47adfd93969139f))

### Features

- **plot_base**: Add option to specify units
  ([`3484507`](https://github.com/bec-project/bec_widgets/commit/3484507c75500dc1b1a53853ff01937ad9ad8913))

### Refactoring

- **server**: Minor cleanup of imports
  ([`8abebb7`](https://github.com/bec-project/bec_widgets/commit/8abebb72862c44d32a24f5e692319dec7a0891bf))

- **toolbar**: Add warning if no parent is provided as it may lead to segfaults
  ([`4f69f5d`](https://github.com/bec-project/bec_widgets/commit/4f69f5da45420d92fd985801a8920ecf10166554))


## v2.7.1 (2025-05-26)

### Bug Fixes

- **signal-combobox**: Bug fix in signal combobox that crashed upon switching from device to signal
  input
  ([`1a4eb1d`](https://github.com/bec-project/bec_widgets/commit/1a4eb1db67ff6cfc45ce91cd264ae2818a57230a))

- **signal-line-edit**: Fix signal_line_edit validity check; closes #610
  ([`ec740d3`](https://github.com/bec-project/bec_widgets/commit/ec740d31fdea561f1ed9274ea79b7be3b6ecba11))

### Refactoring

- Add rpc interface to signal_line_edit/combobox; add user access methods
  ([`a8811c9`](https://github.com/bec-project/bec_widgets/commit/a8811c9d914feacf08f2f1f1aaf16302cd320ba3))

### Testing

- **input-widgets**: Add e2e tests to test widget inputs with demo config of bec.
  ([`f57950c`](https://github.com/bec-project/bec_widgets/commit/f57950c4e3b0b5eab7bc303eaead89f7e50e2804))


## v2.7.0 (2025-05-26)

### Bug Fixes

- **image/image_selecetion**: Toolbar selection tool size adjusted
  ([`e12e9e5`](https://github.com/bec-project/bec_widgets/commit/e12e9e534d6913223b741bff31bed6674ae4c0e6))

- **plot_base/mouse_interactions.py**: Fixed parent
  ([`66e9445`](https://github.com/bec-project/bec_widgets/commit/66e9445760f2796c008d08feba54c3d48e4a9cfb))

### Features

- **image**: Roi plots with crosshair cuts added
  ([`ce88787`](https://github.com/bec-project/bec_widgets/commit/ce88787e881d12384dd3a25b75fadda1f2280c81))


## v2.6.0 (2025-05-26)

### Bug Fixes

- **image_roi**: Position can be set from rpc
  ([`41b7ca8`](https://github.com/bec-project/bec_widgets/commit/41b7ca8e649d39dd21d09febfa8aabfc8f6f98fc))

### Chores

- Migrate issue template to github form syntax
  ([`05489a1`](https://github.com/bec-project/bec_widgets/commit/05489a1c563e20a49fe34d4df97ca0c3c23d8634))

### Continuous Integration

- Add pr issue sync
  ([`53377d2`](https://github.com/bec-project/bec_widgets/commit/53377d26e2767b3df7c788330c4d592fc12051ed))

### Features

- **image_roi_tree**: Gui roi manager for image widget
  ([`a939c3b`](https://github.com/bec-project/bec_widgets/commit/a939c3b1c4a7bcf1322f2d1d330fdb721ea04d56))

- **waveform**: Lmfitdialog cleanup after close
  ([`a020f2d`](https://github.com/bec-project/bec_widgets/commit/a020f2dc7e537493ce4aff5d88ea003956624869))

### Refactoring

- **image_roi**: Glowing handles for Rectangle roi
  ([`7a531c1`](https://github.com/bec-project/bec_widgets/commit/7a531c17d6a4411550600ddc8bb9d56ee777259d))


## v2.5.4 (2025-05-22)

### Bug Fixes

- **dock_area**: Menu to add LogPanel into DockArea is temporary disabled
  ([`d4def09`](https://github.com/bec-project/bec_widgets/commit/d4def09a4ecc024fd7e0e90fd975799066e7bb58))


## v2.5.3 (2025-05-22)

### Bug Fixes

- **server**: Simplefilelikefromlogoutputfunc added encoding for stdout
  ([`bcab66b`](https://github.com/bec-project/bec_widgets/commit/bcab66b1871fcb522a99859bde0c35bda2570e3a))

### Continuous Integration

- Reusable actions for installing bec widgets
  ([`a345253`](https://github.com/bec-project/bec_widgets/commit/a345253c6e6ca7e4dba710b91c39cba0085251e5))


## v2.5.2 (2025-05-22)

### Bug Fixes

- Update gitignore
  ([`f8276f0`](https://github.com/bec-project/bec_widgets/commit/f8276f02245d4263e94dfd018060aef28d787f25))

### Documentation

- Fix build process for sphinx
  ([`8227c44`](https://github.com/bec-project/bec_widgets/commit/8227c44c33d573874b9a4c74ae9a03a370adcb18))


## v2.5.1 (2025-05-21)

### Bug Fixes

- **ui loader**: Fix loader for widget plugins
  ([`a7ae856`](https://github.com/bec-project/bec_widgets/commit/a7ae856c8f073b4af10b0f0b129dba4fc02bc2aa))

### Documentation

- Add kwargs to example
  ([`06f43e4`](https://github.com/bec-project/bec_widgets/commit/06f43e488355470331a3bdf28cfe973a4440fc6d))

- **developer**: Fix hello world example
  ([`5ec9697`](https://github.com/bec-project/bec_widgets/commit/5ec969727116cee6e7fb4ab05c0e9ab142f24be6))


## v2.5.0 (2025-05-20)

### Continuous Integration

- Try uv for test env setup
  ([`6ee0f50`](https://github.com/bec-project/bec_widgets/commit/6ee0f5004d6c840a31a9394f5d1610f635e9b83b))

### Features

- **image_rois**: Image rois with RPC can be added to Image widget
  ([`1d018e8`](https://github.com/bec-project/bec_widgets/commit/1d018e863ca0cdb3274002cf35d69a6961aaf07d))


## v2.4.3 (2025-05-19)

### Bug Fixes

- Twine upload key
  ([`f064baa`](https://github.com/bec-project/bec_widgets/commit/f064baae68d242035128b73a32a18fdddf423dfc))


## v2.4.2 (2025-05-19)

### Bug Fixes

- Push release using GH_token
  ([`1e344ea`](https://github.com/bec-project/bec_widgets/commit/1e344eacb79659aab9bb4a7568a88fc93bba2238))


## v2.4.1 (2025-05-19)

### Bug Fixes

- Skip actions on new tags
  ([`a00d510`](https://github.com/bec-project/bec_widgets/commit/a00d510a751900a4deb5f24a91cd1822ef7c1a10))


## v2.4.0 (2025-05-19)

### Bug Fixes

- (#572) signal input base filter
  ([`7d7a886`](https://github.com/bec-project/bec_widgets/commit/7d7a88669fcdb47089c5789212ebdd0c92d14a88))

use name attribute rather than value from Kind, to compare with kind_str

- (#612) fix additional MD form
  ([`d915d2f`](https://github.com/bec-project/bec_widgets/commit/d915d2f507fa9063d3dd95ddba5184fd4a3ca9b7))

makes sure the form is validated on any changes of the additional metadata table model so that they
  are propagated to the scan control widget even when nothing is entered in the standard form

- **device_input**: Remove unnecessary lowercase conversion for device selection
  ([`abbf7a7`](https://github.com/bec-project/bec_widgets/commit/abbf7a7f4475100a18f1971cc7a3b1d779b120f3))

- **entry_validator**: Device signals retrieved from ._info instead of .describe(), close #570
  ([`a42dcec`](https://github.com/bec-project/bec_widgets/commit/a42dcec6d478e16c5f8662c7b57f62ca5d36aea7))

- **layout_manager**: Adding relative widget is shifting whole column to not destroy previous layout
  ([`88a17a5`](https://github.com/bec-project/bec_widgets/commit/88a17a566cfa86aac2a48ca94fde5ac3c8225a9c))

- **side_panel**: Side panel can be open without icon; toolbar can be hidden if not needed
  ([`aed450e`](https://github.com/bec-project/bec_widgets/commit/aed450ef2c3b3fdbdbc59203ba443eaa91cfa4d6))

- **workflows**: Update ophyd_devices clone URL to use GitHub
  ([`dbb3a1c`](https://github.com/bec-project/bec_widgets/commit/dbb3a1c1fb1e89292b11e0e72f6b82a5cbb3bfe6))

### Chores

- Update issue templates
  ([`85de24a`](https://github.com/bec-project/bec_widgets/commit/85de24aa8969215f51b1fb324f39cd214037b014))

- Update license
  ([`3a5fa3d`](https://github.com/bec-project/bec_widgets/commit/3a5fa3d01a0ddef0f3b750231131e6c7d4f64dd1))

### Continuous Integration

- Add ci status badge
  ([`f531734`](https://github.com/bec-project/bec_widgets/commit/f5317341bfc059fb4236fdc9eccf766cc88f54ff))

- Add codecov upload
  ([`95ef265`](https://github.com/bec-project/bec_widgets/commit/95ef26565bd7a1a80952384c2b64d670ae85e310))

and remove other coverage solution

- Add coverage report
  ([`16e1670`](https://github.com/bec-project/bec_widgets/commit/16e167019f3fae6e4d99908cd86b80be1ce3ec2b))

- Add deploy ssh key to release job
  ([`a17e7a0`](https://github.com/bec-project/bec_widgets/commit/a17e7a0d52c2569022ee64709d160df0e8cd1ccd))

- Add generate-cli test
  ([`e60d0cb`](https://github.com/bec-project/bec_widgets/commit/e60d0cb5ca07739724ab0a45c72771534f176ba6))

- Add github workflows
  ([`8345dac`](https://github.com/bec-project/bec_widgets/commit/8345dacb26083de7dac5c7c5213c8d3696b96625))

- Add known hosts
  ([`94bcfff`](https://github.com/bec-project/bec_widgets/commit/94bcfff72475ef85121a8d630833440fc4b1a215))

- Add links to badges
  ([`507ac10`](https://github.com/bec-project/bec_widgets/commit/507ac10e8df1563632a1823a14c7b6ed5681b3d2))

Co-authored-by: Copilot <175728472+Copilot@users.noreply.github.com>

- Add semantic-release job
  ([`8eee92e`](https://github.com/bec-project/bec_widgets/commit/8eee92e5cf89ee1eb35fd56d6dd93a2110e0daa9))

- Build with ssh key
  ([`52d8e4b`](https://github.com/bec-project/bec_widgets/commit/52d8e4b332f7ec61bb580ece5c98274d9d6bc093))

- Coverage
  ([`a301d37`](https://github.com/bec-project/bec_widgets/commit/a301d37c4f655c70637f3c0cf15c2f4c3a4db353))

- Don't duplicate push & PR
  ([`7584af4`](https://github.com/bec-project/bec_widgets/commit/7584af4e44913f714fa09f00db4b3a05df5820a4))

- Exclude test dir from coverage report
  ([`8cf1f09`](https://github.com/bec-project/bec_widgets/commit/8cf1f09926bdcb899040ea75b7e38a04225b022c))

- Fix job permissions for release
  ([`dea2b44`](https://github.com/bec-project/bec_widgets/commit/dea2b44e6a58584672aae60f2e2d87f134166c43))

- Fix missing build dependencies
  ([`dc70ea6`](https://github.com/bec-project/bec_widgets/commit/dc70ea6dfb285c48c850e5eb9e54f3af4e37eec9))

- Fix missing build dependencies
  ([`133ddda`](https://github.com/bec-project/bec_widgets/commit/133ddda3e365ce661b74452011ac6cf26b819002))

- Fix upload to codecov
  ([`e3205d6`](https://github.com/bec-project/bec_widgets/commit/e3205d6c97af83030f16fece97aacf7d72e39588))

- No cov report with failed tests
  ([`59d87e1`](https://github.com/bec-project/bec_widgets/commit/59d87e1c2f7364c4125e6874d1edc324b7927d5d))

- Only run tests if formatter passes
  ([`42502f6`](https://github.com/bec-project/bec_widgets/commit/42502f6eeda67eecacc80a3d84c68186b47570be))

- Tidy workflow names
  ([`4838864`](https://github.com/bec-project/bec_widgets/commit/483886495daadf38a99cb313d529bbe834ff9d40))

- Use custom semver action
  ([`d7bd61f`](https://github.com/bec-project/bec_widgets/commit/d7bd61f69e7198529aed581cbcc851e57fdd9a1e))

- Use ssh key for push
  ([`7f67d28`](https://github.com/bec-project/bec_widgets/commit/7f67d28887d80cd4f4bab1bc4aa4722a322e55fc))

- **workflows**: Update git clone URL for BEC repository to use GitHub
  ([`ca82115`](https://github.com/bec-project/bec_widgets/commit/ca8211572fbd7481325a2dfd0511eb76a528f103))

### Documentation

- Add badge for code style, version and license
  ([`aee83e1`](https://github.com/bec-project/bec_widgets/commit/aee83e1a9eeb53dd25c6648385bd329d9dd43f8e))

- Badges extravaganza
  ([`d712944`](https://github.com/bec-project/bec_widgets/commit/d712944e6b9d3bedca7d13aefad3d3af461518c3))

- Fix license reference
  ([`d9b60c6`](https://github.com/bec-project/bec_widgets/commit/d9b60c6cc9b1387e5451250e26dcaf5c3fd27697))

### Features

- Add web console
  ([`56b6a0b`](https://github.com/bec-project/bec_widgets/commit/56b6a0b8c27e4f60417df15f87f420848d781e79))

- **modular_toolbar**: Remove action/bundle by id
  ([`d579d89`](https://github.com/bec-project/bec_widgets/commit/d579d894f01d6c09074b6a47ad984264ae901615))

### Refactoring

- **color_button_native**: Color button with OS native dialog separated from the curve tree
  ([`bf3746d`](https://github.com/bec-project/bec_widgets/commit/bf3746da0e23f2e789393cdfe2d9aa9d7b0ff01f))

### Testing

- Coverage report settings
  ([`01870f9`](https://github.com/bec-project/bec_widgets/commit/01870f9cdaa42cf418740833adeb14a2f014e498))


## v2.3.0 (2025-05-09)

### Features

- **bec_connector**: Ability to change object name during runtime
  ([`dc151cd`](https://github.com/bec-project/bec_widgets/commit/dc151cdfe39f1f0507eeee307a35c1677ae4d8c5))


## v2.2.0 (2025-05-09)

### Features

- **launcher**: Add support for launching plugin widget
  ([`1fb680a`](https://github.com/bec-project/bec_widgets/commit/1fb680abb40668e72007c245f32c80112466c46e))

### Refactoring

- **launch_window**: Widget tile added
  ([`b9e56c9`](https://github.com/bec-project/bec_widgets/commit/b9e56c96cbae561beb893cedb7d18e9b6a7bfc76))


## v2.1.3 (2025-05-07)

### Bug Fixes

- **bec-dispatcher**: Fix reference to boundmethods to avoid duplicated subscriptions
  ([`cf59d31`](https://github.com/bec-project/bec_widgets/commit/cf59d311132cd1a21f1893c19cc9f2a7e45101d0))


## v2.1.2 (2025-05-06)

### Bug Fixes

- **waveform**: Ignore callbacks for on_async_readback from QtSender objects that are already
  destroyed; closes #497
  ([`64a4824`](https://github.com/bec-project/bec_widgets/commit/64a48240546846fdf4541c2adf3a0a5a0829f948))

### Build System

- Remove flush-redis from ci job
  ([`a6c479e`](https://github.com/bec-project/bec_widgets/commit/a6c479e42ea2a47c45e5a323bb3072bab503ecf1))

### Refactoring

- **bec-progressbar**: Add private method for bec_progressbar, udate client file
  ([`37f0024`](https://github.com/bec-project/bec_widgets/commit/37f002427ad5da01164ae3b0f4983695fe61c243))

- **bec-status-box**: Add get_server_state user_access method to BECStatusBox
  ([`1619446`](https://github.com/bec-project/bec_widgets/commit/1619446ec9839cfa1c666a3790a0c2abc449c4a8))


## v2.1.1 (2025-05-06)

### Bug Fixes

- Import add operator in client
  ([`55f7efc`](https://github.com/bec-project/bec_widgets/commit/55f7efc4f586128dfb66fc6a8eb5d3a9f32bf61e))

### Refactoring

- Supply bec designer filename to function
  ([`be72c9f`](https://github.com/bec-project/bec_widgets/commit/be72c9f2708c93dab24d4383f5622e38cf1dc8a2))


## v2.1.0 (2025-05-05)

### Bug Fixes

- Ensure rpc object do not collide with protected names
  ([`94463af`](https://github.com/bec-project/bec_widgets/commit/94463afdba11fe2da5958a371ef49572889b8622))

### Chores

- **formatter**: Upgrade to black v25
  ([`452124b`](https://github.com/bec-project/bec_widgets/commit/452124b528c41db14d1e34ab98db95f6f7230ad6))

### Continuous Integration

- Install dev dependencies for formatter
  ([`fff4af2`](https://github.com/bec-project/bec_widgets/commit/fff4af2489bdea0cf4f6f8db68db59fba411c25e))

### Features

- **SafeSlot**: Slot parameters can be overridden with kwarg; add option to raise
  ([`9387275`](https://github.com/bec-project/bec_widgets/commit/93872758517177503b1f868376a6095670131844))

### Refactoring

- **colormap_widget**: Widget is rounded
  ([`02563b1`](https://github.com/bec-project/bec_widgets/commit/02563b10f3c90bddc069446dfe4137aa5a9727cb))

### Testing

- **Dock**: Add validation for new dock creation with invalid name
  ([`c16b9dc`](https://github.com/bec-project/bec_widgets/commit/c16b9dce9ce629b794d731cd7f3282a59f8b8c59))


## v2.0.3 (2025-05-02)

### Bug Fixes

- **generate_cli**: Apply isort config
  ([`770dbd4`](https://github.com/bec-project/bec_widgets/commit/770dbd4b63baba588871a4d4ffa77d44872d085b))

- **image_item**: Wrong user access name for rotation
  ([`58a0bc7`](https://github.com/bec-project/bec_widgets/commit/58a0bc79742e7e7578988711a9840ed6041d9a69))

### Continuous Integration

- Add job to test that the generated client is up to date
  ([`d22035f`](https://github.com/bec-project/bec_widgets/commit/d22035f8974ac51ae1b6efc0e2b3749ca0a674ff))


## v2.0.2 (2025-05-01)

### Bug Fixes

- **plot_base**: No content margin for plot_widget window
  ([`1b78840`](https://github.com/bec-project/bec_widgets/commit/1b78840fd87ea0f156c73beeb57c6c06f685f7b1))


## v2.0.1 (2025-04-30)

### Bug Fixes

- **dock_area**: Restore state safeguard to not pass none to pyqtgraph restoreState
  ([`9079ddd`](https://github.com/bec-project/bec_widgets/commit/9079ddd7278ede7a9a12d7b39797154e83659c20))


## v2.0.0 (2025-04-29)

### Bug Fixes

- Add designer plugin for ScanMetadata
  ([`43e1aa9`](https://github.com/bec-project/bec_widgets/commit/43e1aa9505cfa6e87b4fce1d065efb48b4111190))

- Add support for 'add_slice', add downsampling for performance improvements. add tests
  ([`7f7891d`](https://github.com/bec-project/bec_widgets/commit/7f7891dfa54588f5d902448b760f141b183a7fa1))

- Broadcast context manager to emit registry changes just once
  ([`a5f06c8`](https://github.com/bec-project/bec_widgets/commit/a5f06c8f8380156a763445a69df29ee0e62e434c))

- Bugfix in cleanup of ScatterWaveform ScatterCurve; closes #520
  ([`1d09107`](https://github.com/bec-project/bec_widgets/commit/1d091071e1179821bb1dcd47fb97f3d0959b972f))

- Change default colormap to plasma
  ([`074bbbc`](https://github.com/bec-project/bec_widgets/commit/074bbbc16648849bdfcfc28b2c520b0e38dd07c2))

- Create widget enum programatically
  ([`7726d83`](https://github.com/bec-project/bec_widgets/commit/7726d83b6834b8145e48e709e2f839fb0ec1b971))

- Ensure provided dock and dock_area names are valid and defaults are snake_case
  ([`0ac14a7`](https://github.com/bec-project/bec_widgets/commit/0ac14a74b851578fff668fb8c6722f990130831d))

- Expose common classes from bec_widgets package
  ([`28ae0d2`](https://github.com/bec-project/bec_widgets/commit/28ae0d2b577d7c926ee54690898fe8e327e1229f))

- Forward parent to children
  ([`1fc6125`](https://github.com/bec-project/bec_widgets/commit/1fc61253699425a2bf64a0f8b560f8474549b841))

- Import from qtpy instead of PySide6
  ([`fef07ac`](https://github.com/bec-project/bec_widgets/commit/fef07ac8e12399e7e49bcd673a5fc7cbf713bc50))

- Proper cleanup of progressbar
  ([`8ff2063`](https://github.com/bec-project/bec_widgets/commit/8ff2063bc8978c5b2a97f720d5da055e8ec08f0c))

- Rpc access enabled for certain widgets.
  ([`ef4a52c`](https://github.com/bec-project/bec_widgets/commit/ef4a52cc17748f35ed627170b1025e6e028d70b8))

- Server shutdown widgets
  ([`75b2446`](https://github.com/bec-project/bec_widgets/commit/75b24467def65284ea6b6114b25098437e31ec95))

- Support auto_range_x/y for viewAll during measurement
  ([`af28e2e`](https://github.com/bec-project/bec_widgets/commit/af28e2e433c9b0233436da850be97cd63df90a74))

- Unique name for widgets, fix new method for docks; closes #534
  ([`77f9d42`](https://github.com/bec-project/bec_widgets/commit/77f9d425765061f137c997062a3bf769a939bc64))

- Warning in logpanel
  ([`1d7b423`](https://github.com/bec-project/bec_widgets/commit/1d7b423bb307b6aae3879987776310c14380895d))

- chain a signal to the child BecLogsQueue rather than passing the signal instance in

- Wrap fetching plugin widgets in case of errors
  ([`ef14831`](https://github.com/bec-project/bec_widgets/commit/ef148317dea9c7ff985b2a3ff06ccdb37258153f))

- **auto_updates**: Fix condition to skip auto update
  ([`18e4ba6`](https://github.com/bec-project/bec_widgets/commit/18e4ba6cfe9f67512efbd3989156de5670aab3fe))

- **bec_connector**: Add assertion to ensure BECConnector is used with a QObject; closes #475
  ([`1921444`](https://github.com/bec-project/bec_widgets/commit/1921444e152e06c4decc790452f3c496cf8ee961))

- **bec_connector**: Add setObjectName method to update object name and broadcast if registered;
  closes #472
  ([`064343a`](https://github.com/bec-project/bec_widgets/commit/064343acf2631e4ae62b2a5e08bc08087246570c))

- **bec_connector**: Call cleanup on widgets if the parent was deleted
  ([`fc1cdc8`](https://github.com/bec-project/bec_widgets/commit/fc1cdc814fc3c44a571c20986bc627935f90ff91))

- **bec_connector**: Improve cleanup handling on deleted parent to prevent errors
  ([`3709cdc`](https://github.com/bec-project/bec_widgets/commit/3709cdc86671e5219afca7a8e11bdd01f03dd30e))

- **bec_connector**: Move RPC registration into single shot method to ensure the rpc name is in sync
  ([`3b16c9f`](https://github.com/bec-project/bec_widgets/commit/3b16c9f5a2f7f16b23f25560b1e8fb4e42359ef0))

- **bec_queue**: Set parent for toolbar buttons
  ([`cdc613b`](https://github.com/bec-project/bec_widgets/commit/cdc613b6e7d7eac806d458515321590e9344244a))

- **becconnector**: Widgets can be flagged as root widget, skipping the BECMainWindow in CLI usage
  ([`061f348`](https://github.com/bec-project/bec_widgets/commit/061f3481daae6844a83c44e9caca7ed56a1bb100))

- **becconnector,widgets**: Parent_id is always fetched from the real bec widget parent; all widgets
  adjusted; hardcoded parent_ids removed
  ([`f35f4c4`](https://github.com/bec-project/bec_widgets/commit/f35f4c4b295139b99a2dad9e8241f900d2565aeb))

- **BECGuiClient**: Add launch_script parameter to dock area creation
  ([`06a4954`](https://github.com/bec-project/bec_widgets/commit/06a4954d3da44c6805232d34e47e242b28ba7fd1))

- **cleanup**: Prevent double cleanup by tracking object destruction state
  ([`fde9120`](https://github.com/bec-project/bec_widgets/commit/fde912005db61a60707e7181c3425a4557bdc011))

- **cli**: Add type ignore comment to generated files
  ([`d171255`](https://github.com/bec-project/bec_widgets/commit/d1712552ffd1118845dc7121218df86ce10e8750))

- **client**: Import reduce
  ([`8cca510`](https://github.com/bec-project/bec_widgets/commit/8cca510fa1cbda00a07edbef9d36fdd74e63d201))

- **client**: Regenerated client
  ([`c97db6a`](https://github.com/bec-project/bec_widgets/commit/c97db6aaae81d08019a13c344414c16c42691654))

- **client**: Rpc API adjusted for DockArea, ImageItem and Waveform
  ([`6ca4aa0`](https://github.com/bec-project/bec_widgets/commit/6ca4aa0f9b9d5ace9fb1e174219f4da5617ebbac))

- **client_utils**: Simplify RPC client instantiation in BECGuiClient
  ([`96b31a4`](https://github.com/bec-project/bec_widgets/commit/96b31a450998aca2b7ac94138b07223418d2bacd))

- **colormap_widget**: Size policy fixed
  ([`1cc2a98`](https://github.com/bec-project/bec_widgets/commit/1cc2a9848906a7013e86687976d42d4b9676b25f))

- **compact_popup**: Forward close event
  ([`e0f146b`](https://github.com/bec-project/bec_widgets/commit/e0f146beeb34367a4d3454a7012af4728d594b9b))

- **crosshair**: Adapted for 2D image
  ([`a85402d`](https://github.com/bec-project/bec_widgets/commit/a85402dde1af1d9c4a154892c46422ac3e1f22f9))

- **curve**: Fix unique names for custom curves
  ([`8e846d4`](https://github.com/bec-project/bec_widgets/commit/8e846d449955ded3cb8090e44ea36d26efccb80e))

- **dark-mode-button**: Fix parent passed to QObjects in various classes
  ([`a06f060`](https://github.com/bec-project/bec_widgets/commit/a06f0600c1c9a80436f01533a82905a6f3633895))

- **designer**: Avoid touching deleted widgets during init as QtDesigner will segfault
  ([`4381fcc`](https://github.com/bec-project/bec_widgets/commit/4381fcc4c212cd03ce91f1638dc361c3315f8c45))

- **designer-plugin-generator**: Enhance super constructor validation for new style classes
  ([`6318b2d`](https://github.com/bec-project/bec_widgets/commit/6318b2d822be0ded561a1afd0d485158614e2406))

- **device_input_base**: Removed enums from Pydantic models to make them serialisable
  ([`43b747e`](https://github.com/bec-project/bec_widgets/commit/43b747ec8a761530d78b26650b0ec2ee4581ffaf))

- **dock_area**: Close BECMainWindow if dock area is central widget
  ([`e725de3`](https://github.com/bec-project/bec_widgets/commit/e725de3c4504d43fbcad25d69c5cb8cbe7a70867))

- **docs**: Update copyright year to be dynamic
  ([`f2d5b57`](https://github.com/bec-project/bec_widgets/commit/f2d5b57e86d0c9d690b8d9f988035427608f0b4c))

- **entry_validator**: Validator reports list of signal if user chooses the wrong one
  ([`da05877`](https://github.com/bec-project/bec_widgets/commit/da05877dd04fa618cdb45268cb62df602a5e808f))

- **image**: Imageitem remove adjusted to disconnect and remove current displayed image
  ([`98f159b`](https://github.com/bec-project/bec_widgets/commit/98f159b25f6bf7e1f2dd76726d7ab66a0baf88de))

- **launch_window**: Redesign
  ([`7e65d4f`](https://github.com/bec-project/bec_widgets/commit/7e65d4f2d6d840d3895e023f5cd090a56ea6e5f3))

- **launch_window**: Return None when cancelling the ui file launcher
  ([`b3dbe92`](https://github.com/bec-project/bec_widgets/commit/b3dbe922dea2cea9190d1583bd6b69f1a45d6b90))

- **launch_window**: Update LaunchTile icon to use new UI loader tile image
  ([`3cd6e05`](https://github.com/bec-project/bec_widgets/commit/3cd6e05b2478654210049ca8e1756ad592f1da81))

- **launcher**: Hide launcher when launcher is closed even though it is not the last widget
  ([`6e7920c`](https://github.com/bec-project/bec_widgets/commit/6e7920c119824650006e7357ca2f4ff95d413e13))

- **lmfit_dialog_vertical**: Vertical sizePolicy fixed
  ([`584b945`](https://github.com/bec-project/bec_widgets/commit/584b94500565a33e5daed86b7552ec54f1135cf6))

- **main_window**: Connected to theme change
  ([`11feeff`](https://github.com/bec-project/bec_widgets/commit/11feeff37ce0b02fcbc8e506c67c14e1fc5e0cb6))

- **main_window**: Show app id only when connected to redis
  ([`be72268`](https://github.com/bec-project/bec_widgets/commit/be722683a7cc7b215c572f9c2e996839b010b64e))

- **moduar-toolbar**: Fix cleanup of modular toolbar and dock_area
  ([`c70cd9d`](https://github.com/bec-project/bec_widgets/commit/c70cd9d6e8f7ea9d5f81b10ac437cdcc9ee900e9))

- **motor_map**: Limit map creating optimized
  ([`9f2a083`](https://github.com/bec-project/bec_widgets/commit/9f2a083abbcfb465ebea9acee8263dcc9a6da5d9))

- **plot_base**: Ability to set y label suffix
  ([`890b501`](https://github.com/bec-project/bec_widgets/commit/890b50115fef845c2a77242fdb05863d2eec4a00))

- **plot_base**: Aspect ratio removed from the PlotBase
  ([`19d8aeb`](https://github.com/bec-project/bec_widgets/commit/19d8aeb16249a1093cfec124d0ebdf6af11d94a8))

- **plot_base**: Axis setting filter for relevant properties
  ([`0204d9c`](https://github.com/bec-project/bec_widgets/commit/0204d9c86f9665dcefdcbe7f49ac23918d74dd66))

- **plot_base**: Do not enable inner axes when label is changed
  ([`98eda03`](https://github.com/bec-project/bec_widgets/commit/98eda03f4d6d449605d5559a1db44c900d93cb79))

- **plot_base**: Enable popup property fixed
  ([`30db183`](https://github.com/bec-project/bec_widgets/commit/30db18367e9c6d6375fda970a1bb255d966cba5a))

- **plot_base**: Fix cleanup of popups if popups are still open when PlotBase is closed
  ([`39cf4dd`](https://github.com/bec-project/bec_widgets/commit/39cf4ddd5a033ee7f589d508f765669186e776bc))

- **plot_base**: Improved handling of matplotlib exporter errors
  ([`4f9514f`](https://github.com/bec-project/bec_widgets/commit/4f9514fbd1ff0059248d3b7b5b4fcd85c3eb9c72))

- **plot_base**: Inner and outer axis setting in popup mode
  ([`055b968`](https://github.com/bec-project/bec_widgets/commit/055b96818aa69d66119caee9a3e8c24575ce60b4))

- **plot_base**: Update mouse mode state on mode change
  ([`fc24c8b`](https://github.com/bec-project/bec_widgets/commit/fc24c8b3a5f9cd55fb3d49f753b53a65a2a0fa26))

- **plot_framework**: All widgets, popups and side menus cleanups adjusted
  ([`337a332`](https://github.com/bec-project/bec_widgets/commit/337a332ed123f99729b8cf6869f7fe4b056c2b16))

- **plot_indicators**: Cleanup adjusted
  ([`4865341`](https://github.com/bec-project/bec_widgets/commit/48653410101a2a38d5067fbfca7712d255d89625))

- **plot_indicators**: Plot indicators added to the PlotBase
  ([`42e3b9c`](https://github.com/bec-project/bec_widgets/commit/42e3b9c13786e67220874a1275a3d9ee9515541a))

- **positioner-indicator**: Fix property setters for position indicator
  ([`1910993`](https://github.com/bec-project/bec_widgets/commit/1910993b2b3d30ecb8e4977b4a362f46adae3c75))

- **progress-ring-bar**: Fix parent inheritance and cleanup of ring objects; closes #496
  ([`b460ea9`](https://github.com/bec-project/bec_widgets/commit/b460ea9955318879ddfe4f9ae963249ba342bbb5))

- **ring-progress-bar**: Fix bug in disconnect slot of rings, enable 'scan' mode as default for init
  with first ring
  ([`7c303d0`](https://github.com/bec-project/bec_widgets/commit/7c303d01294493a55fd26db8c1475e8c58b3e492))

- **ring_progress_bar**: Replaced hard-coded endpoints by MessageEndpoints
  ([`e4e9feb`](https://github.com/bec-project/bec_widgets/commit/e4e9febc98268a4b6b9774b253419e88ea044811))

- **round_frame**: Orientation can be vertical
  ([`c1bbb16`](https://github.com/bec-project/bec_widgets/commit/c1bbb16dad481c628e7680180d7250ba8a560c46))

- **round_frame**: Roundframe removed from BECWidget inheritance
  ([`b58a098`](https://github.com/bec-project/bec_widgets/commit/b58a098ed4afbe62721fd2bf8497f363deecbfa6))

- **rpc**: Call close on container widget if needed
  ([`a13de45`](https://github.com/bec-project/bec_widgets/commit/a13de45131309771c1438407f3733a8c0897d495))

- **rpc-base**: Deprecate widget_name in favor of object_name; closes #499
  ([`86647b9`](https://github.com/bec-project/bec_widgets/commit/86647b9b7e2fa111105ae483808883a624fa4cd6))

- **rpc_base**: Ensure message wait event is set after processing RPC response
  ([`4dc59aa`](https://github.com/bec-project/bec_widgets/commit/4dc59aa5e9b15e5ec40401e80e7965acd88e2fce))

- **rpc_base**: Timeout run_rpc 3s
  ([`8558b46`](https://github.com/bec-project/bec_widgets/commit/8558b46114760a9434eaa827f81d5fd9d047112f))

- **rpc_register**: _lock and _skip_broad_cast moved to instance attributes
  ([`8d17f7e`](https://github.com/bec-project/bec_widgets/commit/8d17f7e32f81894294d7da472268e8d9eb3bb74b))

- **rpc_register**: Change add_rpc parameter type to BECConnector and add object_is_registered
  method
  ([`82b8265`](https://github.com/bec-project/bec_widgets/commit/82b82659b7919b15d629375866302624b5b6e457))

- **rpc_register**: Lock changed to RLock
  ([`6c90ca3`](https://github.com/bec-project/bec_widgets/commit/6c90ca31078d97124a3ad535ffe83da138558d67))

- **rpc_server**: Broadcasted data check
  ([`c36852b`](https://github.com/bec-project/bec_widgets/commit/c36852b2ef762cdae3fde569bbd0d5f2f6f2725b))

- **rpc_server**: Enhance serialization logic for BECConnector objects and fix return types
  ([`125afc8`](https://github.com/bec-project/bec_widgets/commit/125afc89073b4fc69a3f42650b3d4f6fa6ccaa47))

- **rpc_server**: Update _serialize_bec_connector to include wait parameter for registration check
  ([`d6fccd1`](https://github.com/bec-project/bec_widgets/commit/d6fccd10f5d600ea67cf7b2a5ebb42295d15cdfe))

- **RPCReference**: Setattr added
  ([`a2128ad`](https://github.com/bec-project/bec_widgets/commit/a2128ad8d688995551c5e26974396fd0588b6804))

- **scan_control**: Restore scan parameters always regenerate the arg box, preventing infinite loop
  ([`1f2db92`](https://github.com/bec-project/bec_widgets/commit/1f2db927f50f4f30d43ebe52e39118c7d79994d4))

- **scan_matadata**: Parent passing
  ([`4eaadd1`](https://github.com/bec-project/bec_widgets/commit/4eaadd1545885b111fce3f8cab527a77b8633ff3))

- **scatter_waveform,waveform**: Added QTimer to fetch the last data points after 500ms
  ([`e6795dd`](https://github.com/bec-project/bec_widgets/commit/e6795dd87ccd93cfd53e22cd94d71bffe1ef54dd))

- **serialization**: Add serialization for qpointf
  ([`3ddfeaa`](https://github.com/bec-project/bec_widgets/commit/3ddfeaa49fd4a7fdbff7cae47b90c25720f6dca0))

- **server**: Becdockarea type added
  ([`4a74891`](https://github.com/bec-project/bec_widgets/commit/4a74891184f112751258866b6bc9d800dbc5ed05))

- **server**: Remove window.hide() since widgets will be teared down on kill_server before siginit
  signals is sent
  ([`58b0c7d`](https://github.com/bec-project/bec_widgets/commit/58b0c7ddc1d0b85b35e7e18434c0b83aac01a735))

- **server**: Turn_off_the_lights cleanup fixed for parent_id widgets
  ([`20a86ad`](https://github.com/bec-project/bec_widgets/commit/20a86ad325d36aa5aec73aeda7ff43ea9cc6c1f7))

- **setting_widget**: Added parent kwarg into all settings widgets in plotting framework
  ([`94c2e2d`](https://github.com/bec-project/bec_widgets/commit/94c2e2db6518402207b2a1077bb16403a8e61cee))

- **side_panel**: Side panel menu can be initialized without a title
  ([`112eed6`](https://github.com/bec-project/bec_widgets/commit/112eed694c0ef6eb80ec7a7cfdfbaacf732d5b9f))

- **toolbar**: Update action check handling logic for SwitchableToolBarAction
  ([`ac08bdf`](https://github.com/bec-project/bec_widgets/commit/ac08bdfab2162ac8fd103e60779a76d36e9a3765))

- **type hints**: Add future import to prevent sphinx from crashing
  ([`aff5a51`](https://github.com/bec-project/bec_widgets/commit/aff5a51f4c059ce21ec72cefc263f37df2491480))

- **waveform**: Dap curve flickering
  ([`b03d2ea`](https://github.com/bec-project/bec_widgets/commit/b03d2eaeed4263846c470bc45eba9208ced2370b))

- **waveform**: Error where scan history is empty
  ([`288ea4d`](https://github.com/bec-project/bec_widgets/commit/288ea4dbbde6d5f770c37f4daf377da9ec8fe729))

- **waveform**: Fix dap curve categorization logic
  ([`b91f1fe`](https://github.com/bec-project/bec_widgets/commit/b91f1fe4879e43e71a1be49ce5a206efbae19315))

- **waveform**: Legend is correctly updated when changed from curve dialog
  ([`c2d2c48`](https://github.com/bec-project/bec_widgets/commit/c2d2c484cd1f133f45fe7147616c22c0b5fd5611))

- **waveform**: Signals for x device can be defined from gui
  ([`39164fe`](https://github.com/bec-project/bec_widgets/commit/39164feb18f9e996d97814f58157892e8db816ae))

- **waveform, rpc_reference**: __getitem__ removed form waveform and rpc_reference
  ([`3a82c95`](https://github.com/bec-project/bec_widgets/commit/3a82c95f60cb2b7f0b29a1ea5cdcbfa5bf602af8))

- **website-widget**: Add super().cleanup() in website widget
  ([`8fbd54c`](https://github.com/bec-project/bec_widgets/commit/8fbd54c3aa864623e42b39a1ebf92ba098ba437d))

- **widgets**: Becconnector resolves hierarchy including objectName, parent, parent_id upon init;
  all widgets adjusted
  ([`a1bec75`](https://github.com/bec-project/bec_widgets/commit/a1bec7511549277da231928d989b16ecad0eed1b))

### Build System

- Pyside6 capped to 6.9
  ([`9dabf2c`](https://github.com/bec-project/bec_widgets/commit/9dabf2c66c8023194964b9ad308e06197471f89f))

- **bec_lib**: Raised required version to 3.28.1
  ([`a5f1f47`](https://github.com/bec-project/bec_widgets/commit/a5f1f4781ed9787148053d71e0d12fefe42e142a))

- **dependencies**: Update min bec_lib version to 3.29
  ([`eb0323b`](https://github.com/bec-project/bec_widgets/commit/eb0323b989e96e89d2eb1ff7b648edb43f5fe198))

### Continuous Integration

- **e2e**: E2e tests are saving logs
  ([`d4106c5`](https://github.com/bec-project/bec_widgets/commit/d4106c548e2373463a48268fd991ded7f554e3a6))

### Documentation

- Add docs on widget plugins
  ([`52a9f29`](https://github.com/bec-project/bec_widgets/commit/52a9f29bdcb20a9339a8970508bc0a93ba8bef5f))

- Add missing class doc strings for rpc-enabled widgets
  ([`cfc8272`](https://github.com/bec-project/bec_widgets/commit/cfc8272ac288541d1e20c0840bd2ce6fa930897c))

- Better document logpanel code
  ([`d2c9075`](https://github.com/bec-project/bec_widgets/commit/d2c90757c21e040940a378325cad75c4d94470f9))

- Grammar improvement
  ([`1fe052e`](https://github.com/bec-project/bec_widgets/commit/1fe052e9da9e44bf9872db0d42218843a8e6d275))

- Remove BECFigure
  ([`75cc45d`](https://github.com/bec-project/bec_widgets/commit/75cc45d767970e985c566fd4aeccd4394f48dfa3))

- Remove BECFigure from docs, fix wrong api for docs of plotting widgets
  ([`a1c859c`](https://github.com/bec-project/bec_widgets/commit/a1c859c7434357e6fb82f0912314c203fb73e890))

- Replaces instances of QtDesigner with BEC Designer for improved clarity
  ([`60852e2`](https://github.com/bec-project/bec_widgets/commit/60852e228f80f0d2e74813f82bd30f1ba83ff154))

- Review quick_start
  ([`4acf5be`](https://github.com/bec-project/bec_widgets/commit/4acf5befb1dbcc69e8cc7da70ebf5663b9ec15f2))

- Update docs for v2
  ([`25bd905`](https://github.com/bec-project/bec_widgets/commit/25bd905cef987a713e24aca178c04aef1ab59656))

- Update docs for various widgets
  ([`b6695b4`](https://github.com/bec-project/bec_widgets/commit/b6695b45d076dbf3896e94eedcf73d542022d764))

- Update quick_start
  ([`afc818b`](https://github.com/bec-project/bec_widgets/commit/afc818bf7d17f42703c3cebafd2b292b8444647a))

- Updated docs for v2 ([#531](https://github.com/bec-project/bec_widgets/pull/531),
  [`b4af2cc`](https://github.com/bec-project/bec_widgets/commit/b4af2cc77aa0013f4547cd98345b0c77abb7101b))

- **auto_updates**: Update documentation for auto updates functionality and add launcher image
  ([`6630ba1`](https://github.com/bec-project/bec_widgets/commit/6630ba1c421e566bf86ac38701a86eff624395d2))

- **lmfit**: Fix links
  ([`5e4965f`](https://github.com/bec-project/bec_widgets/commit/5e4965fe1f88d18fcc7e6875777ff3eb01ab08ec))

- **plot_base**: Update docstrings for properties and setters
  ([`b085ef6`](https://github.com/bec-project/bec_widgets/commit/b085ef6e730d529149bcb696b1ad4cd9c5220a83))

- **position-indicator**: Update docs for positioner indicator
  ([`2f0d213`](https://github.com/bec-project/bec_widgets/commit/2f0d213e32fd662bfffd4df73b9281fa30cef6e3))

### Features

- Add loader/helper for widget plugins
  ([`ca2bb4f`](https://github.com/bec-project/bec_widgets/commit/ca2bb4f9b42ebaac2fc544d3da36267d93e9903d))

- Add rpc broadcast
  ([`2ba9b4c`](https://github.com/bec-project/bec_widgets/commit/2ba9b4cb236a2182261dfb88398d5ece733ba393))

- Add support for auto updates
  ([`2511056`](https://github.com/bec-project/bec_widgets/commit/2511056557daf0b5dd78d3e85ac4befb8bf8c316))

- Delete bec_app
  ([`8e64b65`](https://github.com/bec-project/bec_widgets/commit/8e64b65c2d3b8a8f3c6e5376e694369b41733da4))

- Deprecated and delete alignment_1d gui
  ([`27ea92d`](https://github.com/bec-project/bec_widgets/commit/27ea92d120cc8ef01fff10341ce0954b4f7fed5d))

- Namespace update for gui, dock_area and docks.
  ([`ac3c5a3`](https://github.com/bec-project/bec_widgets/commit/ac3c5a38e449c2c3e4a1c61d5f9a59acfbf0cab5))

- **auto_update**: Add GUI highlight management for auto updates status
  ([`5f272a6`](https://github.com/bec-project/bec_widgets/commit/5f272a66a4d4f65273d7b2a6709336cd3582d695))

- **auto_updates**: Enforce rpc widget class for subclasses of auto updates
  ([`778230b`](https://github.com/bec-project/bec_widgets/commit/778230b5edf5d24df8a10c78c90ea065510e8344))

- **image**: New Image widget based on new PlotBase
  ([`cb39ff3`](https://github.com/bec-project/bec_widgets/commit/cb39ff3fbde99f4e4bed49dee8a5e5987d257b23))

- **launch_window**: Add custom UI file launching functionality and UI tile
  ([`3089ca1`](https://github.com/bec-project/bec_widgets/commit/3089ca15ec4a8c110d11c57aff2da42f4af5bd08))

- **launch_window**: Add user access permissions
  ([`8efa93d`](https://github.com/bec-project/bec_widgets/commit/8efa93d2d2c5e6c28008e1bbde89e5cc8a01d139))

- **launch_window**: Enhance auto update functionality with selector and dynamic loading
  ([`2965323`](https://github.com/bec-project/bec_widgets/commit/29653239c5cf43313224cc5123d066fcba4b831b))

- **launcher**: Add option for launching with auto updates
  ([`20a1c5d`](https://github.com/bec-project/bec_widgets/commit/20a1c5ddb3cd0763ce69bba5a893f54c56678706))

- **main_window**: Add launcher menu and functionality to show launcher
  ([`55baa84`](https://github.com/bec-project/bec_widgets/commit/55baa84eb6723b30b407092bc36f826b826cc934))

- **motor_map**: New MotorMap widget based on PlotBase
  ([`fec26d7`](https://github.com/bec-project/bec_widgets/commit/fec26d793e14965a719a4d038838418b9a7603bb))

- **multi_waveform**: Multi-waveform widget based on new PlotBase
  ([`77f9616`](https://github.com/bec-project/bec_widgets/commit/77f96160ab348c1a65ceb55986ea4ea75f8be04a))

- **plugin_utils**: Add functionality to retrieve auto update classes from plugins
  ([`c434af9`](https://github.com/bec-project/bec_widgets/commit/c434af9b92d68d08da87112ef424738e5e42ae6e))

- **positioner_box**: Add units QLabel to device UI components and update visibility logic
  ([`f653fc5`](https://github.com/bec-project/bec_widgets/commit/f653fc5f7ebf8ad5297facd739a8a49ea0a06c95))

- **scatter_waveform**: Scatter waveform widget based on new Plotbase
  ([`95fcf01`](https://github.com/bec-project/bec_widgets/commit/95fcf016c32c52330acfd5900a3996c99c4ee01f))

- **server,launcher**: Rpc server separated with the launcher window introduced
  ([`5f27a90`](https://github.com/bec-project/bec_widgets/commit/5f27a9098903ffd8ec27c1b45565f1c113892cca))

- **slot**: Add 'verify_sender' argument to SafeSlot for sender verification
  ([`8eef425`](https://github.com/bec-project/bec_widgets/commit/8eef4253b0507f60f50c06ed48b59a1b19b29644))

- **ui_launch_window**: Add UILaunchWindow class
  ([`45cd82e`](https://github.com/bec-project/bec_widgets/commit/45cd82e6354c72e1e35cd6366aa7aad93f8b12ca))

- **waveform**: New Waveform widget based on NextGen PlotBase
  ([`4bec181`](https://github.com/bec-project/bec_widgets/commit/4bec181f3aff34d9de7d3f9ec012b641c125a661))

- **widget_io**: Added handler for Sliders
  ([`1a0097e`](https://github.com/bec-project/bec_widgets/commit/1a0097e02728b6470217d3a574260f376776d81f))

### Refactoring

- Add fallback to 'index' plotting in case of missmatch in length
  ([`515d7ad`](https://github.com/bec-project/bec_widgets/commit/515d7ad05584086a8e8ac626b476d629e27aacf3))

- Add pragma no cover to various TYPE_CHECKING
  ([`f88dfc8`](https://github.com/bec-project/bec_widgets/commit/f88dfc8f1bbc0819736a4f32bf21682366fd3437))

- Add support to plot against x_data
  ([`0e276d4`](https://github.com/bec-project/bec_widgets/commit/0e276d4c09cddb459688aecf28684a963d8f6613))

- Add template for debugging the cli generator
  ([`f89e74b`](https://github.com/bec-project/bec_widgets/commit/f89e74b199d007cf47f355a1c5e1f582daeea90a))

- Autoupdate disabled
  ([`4e29291`](https://github.com/bec-project/bec_widgets/commit/4e29291b3a0891657a8d2011bcaf1d6e65de125a))

- Cleanup MR
  ([`0b00cd2`](https://github.com/bec-project/bec_widgets/commit/0b00cd24fd43dbc87c81f7dbfae816343f7da4c4))

- Cleanup rpc reference tracking, fix appquit, fix namespace updates edge cases
  ([`7ba93ce`](https://github.com/bec-project/bec_widgets/commit/7ba93ce934cc644ad6340f141a6a0888bd1d3d98))

- Cleanup, fix tests and _top_level dict/windows
  ([`5872253`](https://github.com/bec-project/bec_widgets/commit/58722531232b2290f9fd974bae24877c9d5451f4))

- Fix cleanup bug for BECConnector items, renamed _registry_state to _server_registry
  ([`be83c7d`](https://github.com/bec-project/bec_widgets/commit/be83c7d5f4bc04d110734b491727dc60d8dd61ef))

- Fix cleanup for various widgets, including RoundedFrame
  ([`d05179a`](https://github.com/bec-project/bec_widgets/commit/d05179a519d6419c9631ffdf4fa6aa262966c2ed))

- Improve plotting behaviour from history
  ([`ed2d958`](https://github.com/bec-project/bec_widgets/commit/ed2d958de62223cd796c869b6c8b9b75170e66f5))

- Rearrange base of metadata forms for generic use
  ([`d04770f`](https://github.com/bec-project/bec_widgets/commit/d04770fe913474ec9d4e06b056c85e720d1470c4))

- Set downsampling to auto=True, method 'peak', activate clipToView for (Async)-Curves and fix
  ViewAll hook from pg.view_box menu
  ([`25820a1`](https://github.com/bec-project/bec_widgets/commit/25820a1cdec2cff99ab0d6085aece0e3e7dd9092))

- Tidy client generation and add options
  ([`b492591`](https://github.com/bec-project/bec_widgets/commit/b4925918f7acf31e40971814639be8a6c55d46df))

- **assets**: New icon for ui loader
  ([`e5b5322`](https://github.com/bec-project/bec_widgets/commit/e5b532274ede281456a14b02a99855302603490a))

- **auto_update**: Auto_update changed to be BECMainWindow; removed auto update logic from
  BECDockArea
  ([`56c2827`](https://github.com/bec-project/bec_widgets/commit/56c282714037f733bcfd8a659f34baadcd1aa223))

- **auto_updates**: Move cleanup method from user section to internal section
  ([`ac9224e`](https://github.com/bec-project/bec_widgets/commit/ac9224e5f2d3edcb5b1cc1cbc1a8583f81d0b912))

- **bec_connector**: Replace pyqtSlot with SafeSlot for consistency
  ([`9d6d0b4`](https://github.com/bec-project/bec_widgets/commit/9d6d0b406a812e08ca8417415b5def98b40bdf92))

- **bec_figure**: Becfigure removed
  ([`f76d931`](https://github.com/bec-project/bec_widgets/commit/f76d9319bd13bb52b1ae2524c1c5e44a167cc330))

- **client_utils**: Remove unused auto update attributes from BECGuiClient
  ([`b7795b4`](https://github.com/bec-project/bec_widgets/commit/b7795b4d0ae21641bead0f1f1541f920ae95702a))

- **image_widget**: Old BECImageWidget removed
  ([`de10609`](https://github.com/bec-project/bec_widgets/commit/de10609b3c714b80a14bf6940e86763d0779402b))

- **launch_window**: Remove cleanup method
  ([`9a940bb`](https://github.com/bec-project/bec_widgets/commit/9a940bb8d58f37d1fc24ce4fdb38282d02349efb))

- **launcher,main_window**: Launcher window moved to inherit from BECMainWindow
  ([`99383b7`](https://github.com/bec-project/bec_widgets/commit/99383b77150ca7c74c19c899a0e6a7879b770376))

- **motor_map_widget**: Becmotormapwidget removed
  ([`f878e87`](https://github.com/bec-project/bec_widgets/commit/f878e87ad545e0fe68292030d9f06dee693e0da2))

- **multi_waveform_widget**: Becmultiwaveformwidget removed
  ([`7c31bbd`](https://github.com/bec-project/bec_widgets/commit/7c31bbd9c2e0230e54f4dca0f1e5c4d2cd6e7674))

- **plots**: Plot_next_gen module renamed to plots
  ([`9fb9a1c`](https://github.com/bec-project/bec_widgets/commit/9fb9a1cfd2a94efd5e2a9fcbaa05d65c7b7105ee))

- **plots**: Waveform and image rpc api review
  ([`a3de1f0`](https://github.com/bec-project/bec_widgets/commit/a3de1f0a31dfb9048493fb61983167960577fb97))

- **rpc_reference**: Refactor rpc reference tracking
  ([`bd5e251`](https://github.com/bec-project/bec_widgets/commit/bd5e251ee9396633f419732e43411821726250aa))

- **rpc_server**: Add type hint for _get_becwidget_ancestor method parameter; minor cleanup of
  imports
  ([`cb91ebc`](https://github.com/bec-project/bec_widgets/commit/cb91ebc0c34ae29b6b293996199f4624d36a3cc0))

- **rpc_server**: Add type hints and docstrings for heartbeat and registry update methods
  ([`08168f2`](https://github.com/bec-project/bec_widgets/commit/08168f28d3c5375b9ace9df0d7aa31e33adb97e9))

- **rpc_server**: Cli_server renamed to rpc_server
  ([`6082e7a`](https://github.com/bec-project/bec_widgets/commit/6082e7a6907c2fe15e4e5ebca857fbf8f222d192))

- **tests**: Create dummy scan item moved to client_mocks.py
  ([`0dd9617`](https://github.com/bec-project/bec_widgets/commit/0dd9617e6e5ea756edc344c324451480a62bdae2))

- **ui_loader**: Remove unnecessary parent_id handling
  ([`d60cf6c`](https://github.com/bec-project/bec_widgets/commit/d60cf6c843ecc135a6065d1e913f9f6abb1a483d))

- **ui_loader**: Remove unused import
  ([`a6ce312`](https://github.com/bec-project/bec_widgets/commit/a6ce312f7c60c2babcc37127f7c69d54c1b32573))

- **utils**: Qt_utils moved to utils
  ([`be552d3`](https://github.com/bec-project/bec_widgets/commit/be552d3ece97e7f472c4534b4af8438b95c518aa))

- **waveform_widget**: Removed and replaced by Waveform
  ([`96cff49`](https://github.com/bec-project/bec_widgets/commit/96cff49cd4453fa70d8802653d5afe62d71c6b2a))

### Testing

- Add function scoped rpc_widgets e2e test; closes #510
  ([`36dc174`](https://github.com/bec-project/bec_widgets/commit/36dc174bfedf212532658b84f8ab64971863d292))

- Add IPython client GUI object test module with tab completion
  ([`e3d0d55`](https://github.com/bec-project/bec_widgets/commit/e3d0d5566c50f6a80ba861d4e3e0789f17785a46))

- Add tests for name creation of custom curves, and object name handling
  ([`99d7623`](https://github.com/bec-project/bec_widgets/commit/99d76236cac63042f0d7d1db580dde8aa7cfd214))

- Disable test_bec_dock_rpc_e2e module, issue to fix this created #450
  ([`17f2dda`](https://github.com/bec-project/bec_widgets/commit/17f2dda977025bc422e26289293d3fcbd224a6f6))

- Fix rpc widgets e2e test
  ([`113938e`](https://github.com/bec-project/bec_widgets/commit/113938e71a6dacba37164069e2c795cc9db168d4))

- Fix tests for launcher close / hide behavior
  ([`23fee22`](https://github.com/bec-project/bec_widgets/commit/23fee22ef8f2c22f191dfc1da57b921484ede6cd))

- Fix tests for namespace updates
  ([`f3d3c94`](https://github.com/bec-project/bec_widgets/commit/f3d3c9425d3ed619b978427cea782137beedfb59))

- Qapp must shutdown cli server before checking for leaked QTimer
  ([`d066051`](https://github.com/bec-project/bec_widgets/commit/d06605122e5c2e225650b44ebfc047daa5aa6f55))

- **bec_connector**: Becconnector requires a QObject
  ([`23bdd95`](https://github.com/bec-project/bec_widgets/commit/23bdd95d8c6311d989cb3b807921e3fb2a3d62a0))

- **device_signal_input**: Fix init of device input widget
  ([`31c3b64`](https://github.com/bec-project/bec_widgets/commit/31c3b64d7b157e5e26d44e5288afabef343c5e13))

- **e2e**: E2e tests adjusted for new plotting framework
  ([`378398a`](https://github.com/bec-project/bec_widgets/commit/378398a29b34e43f0cca0a49b08adfcb144e4777))

- **generate_cli**: Fix reference output
  ([`a8adb06`](https://github.com/bec-project/bec_widgets/commit/a8adb064f5011e1708ee2dc0090326f533407260))

- **launch_window**: Add test for launching UI file that raises ValueError for QMainWindow
  ([`33a8a76`](https://github.com/bec-project/bec_widgets/commit/33a8a767f31a57bcfda624d503ed39e0e4578dcb))

- **launch_window**: Add unit tests for LaunchWindow initialization and custom UI file launching
  ([`d5e422c`](https://github.com/bec-project/bec_widgets/commit/d5e422c7fc0e169c35d7f206937e8c7902fbf123))

- **launch_window**: Tests for default and plugin auto updates
  ([`e10f5ec`](https://github.com/bec-project/bec_widgets/commit/e10f5ec088c6937beb26ec468f510a209c7cc782))

- **plot_base**: Test for plot base re-enabled
  ([`b51d637`](https://github.com/bec-project/bec_widgets/commit/b51d637c5ff3418420801cd9b457fc073fa98adc))

- **plot_indicators**: Tests adapted to not be dependent on BECWaveformWidget
  ([`360fe4c`](https://github.com/bec-project/bec_widgets/commit/360fe4c9c3b5c3c1f26e97cb795aef8f4aba3b46))

- **setting_dialog**: Test that settings reject calls cleanup
  ([`8914f1d`](https://github.com/bec-project/bec_widgets/commit/8914f1d50600cab588a6cbecb08d85bfd1a715a1))

- **unit_tests**: Unit tests adjusted to use a modern plotting framework instead of BECFigure
  ([`6ade934`](https://github.com/bec-project/bec_widgets/commit/6ade93435632fa66fb012d92f9b8b548d96e718f))


## v1.25.1 (2025-03-24)

### Bug Fixes

- **positioner_box**: Fixed motor moving flags for spinner
  ([`be274a1`](https://github.com/bec-project/bec_widgets/commit/be274a10fc76528e1e5d6b309678c7fb4e9b890e))

- **positioner_box**: If possible tweak should use the current setpoint instead of the readback
  ([`e5c9dd2`](https://github.com/bec-project/bec_widgets/commit/e5c9dd288c571d29722497a2d40b000d1cffb475))

### Continuous Integration

- Add e2e job for pre_release branches
  ([`d86ef4e`](https://github.com/bec-project/bec_widgets/commit/d86ef4e763b321b1c82be71c9f275abb610fed06))

- Fix conda channels for PSI policy change
  ([`6cf39b3`](https://github.com/bec-project/bec_widgets/commit/6cf39b3796f850294705465adfaf6ad25a71461f))


## v1.25.0 (2025-03-07)

### Features

- **waveform**: Add slice handling and reset functionality for async updates
  ([`7cbebbb`](https://github.com/bec-project/bec_widgets/commit/7cbebbb1f00ea2e2b3678c96b183a877e59c5240))


## v1.24.5 (2025-03-06)

### Bug Fixes

- Add support for additional keyword arguments in widget constructors
  ([`66c6c7f`](https://github.com/bec-project/bec_widgets/commit/66c6c7fa5075dcd5b6729fa3c2166aa821a6c51d))


## v1.24.4 (2025-03-05)

### Bug Fixes

- **cli/server**: Handle RedisError during heartbeat emission to properly close the app even if the
  Redis connection is lost
  ([`2c506ee`](https://github.com/bec-project/bec_widgets/commit/2c506ee3c8bcf924c651fddffe4f3f9a2ffd19a4))


## v1.24.3 (2025-03-05)

### Bug Fixes

- **multi_waveform**: Update on_async_readback to use structured metadata for async updates with
  "add" instead of "extend"
  ([`fa91366`](https://github.com/bec-project/bec_widgets/commit/fa91366dcbb383319dc0a0f26400aa93ee445299))


## v1.24.2 (2025-02-27)

### Bug Fixes

- **e2e**: Added wait time to flaky e2e
  ([`46b1a22`](https://github.com/bec-project/bec_widgets/commit/46b1a228be4ef5eb21ecf6c7020a2cd05d06b61a))


## v1.24.1 (2025-02-26)

### Bug Fixes

- **plot_base**: Ability to choose between popup or side panel gui mode
  ([`3aa2f22`](https://github.com/bec-project/bec_widgets/commit/3aa2f2225fba499b648d191ea27553b6db303c18))

- **toolbar**: Switch Actions for default checked actions fixed
  ([`6d1106e`](https://github.com/bec-project/bec_widgets/commit/6d1106e33e1fc3839244b11a601fb71e81a65e61))

### Refactoring

- **axis_settings**: Spinbox migrated to new BECSpinBoxes
  ([`90a1846`](https://github.com/bec-project/bec_widgets/commit/90a184643aaaaabaa4feb02d2f406fe2bb9daecc))

- **plot_base**: Toolbar buttons adapted for the Switch actions from toolbar; plot export and mouse
  modes consolidated into one switch button
  ([`6f2c240`](https://github.com/bec-project/bec_widgets/commit/6f2c2401ac99b2b8a9af9af76854669a248b516b))

### Testing

- Extended test coverage for axis settings, plot base and qt toolbar action
  ([`8679b5f`](https://github.com/bec-project/bec_widgets/commit/8679b5f08bef8a4a2b6338d9bee4cd70d564f288))


## v1.24.0 (2025-02-26)

### Bug Fixes

- Make scan metadata use collapsible frame
  ([`1c0021f`](https://github.com/bec-project/bec_widgets/commit/1c0021f98b8e0419dba883b891a6035653c0ba0d))

- Replace add'l md table w/ tree view
  ([`42665b6`](https://github.com/bec-project/bec_widgets/commit/42665b69c5cca60a9e5f2d7bd43dbfe5da5a7eb3))

### Code Style

- Isort
  ([`d32952a`](https://github.com/bec-project/bec_widgets/commit/d32952a0d590b03007271427bd85f00b88ef0851))

### Features

- Add expandable/collapsible frame
  ([`5206528`](https://github.com/bec-project/bec_widgets/commit/5206528feccaf192f3d5872ac785470562b493f9))

- Add metadata widget to scan control
  ([`7309c1d`](https://github.com/bec-project/bec_widgets/commit/7309c1dede2ec93bf08f84f13596ce18dfdb1476))


## v1.23.1 (2025-02-24)

### Bug Fixes

- Update redis mock for changes in bec
  ([`6a43554`](https://github.com/bec-project/bec_widgets/commit/6a43554f3b57045325f57bdd5079d7f91af40bb6))


## v1.23.0 (2025-02-24)

### Features

- **bec_spin_box**: Double spin box with setting inside for defining decimals
  ([`f19d948`](https://github.com/bec-project/bec_widgets/commit/f19d9485df403cb755315ac1a0ff4402d7a85f77))


## v1.22.0 (2025-02-19)

### Bug Fixes

- **modular_toolbar**: Add action to an already existing bundle
  ([`4c4f159`](https://github.com/bec-project/bec_widgets/commit/4c4f1592c29974bb095c3c8325e93a1383efa289))

- **toolbar**: Qmenu Icons are visible
  ([`c2c0221`](https://github.com/bec-project/bec_widgets/commit/c2c022154bddc15d81eb55aad912d8fe1e34c698))

- **toolbar**: Update_separators logic updated, there cannot be two separators next to each other
  ([`facb8c3`](https://github.com/bec-project/bec_widgets/commit/facb8c30ffa3b12a97c7c68f8594b0354372ca17))

- **toolbar**: Widget actions are more compact
  ([`ef36a71`](https://github.com/bec-project/bec_widgets/commit/ef36a7124d54319c2cd592433c95e4f7513e982e))

### Features

- **toolbar**: Switchabletoolbarbutton
  ([`333570b`](https://github.com/bec-project/bec_widgets/commit/333570ba2fe67cb51fdbab17718003dfdb7f7b55))

### Refactoring

- **toolbar**: Added dark mode button for testing appearance for the toolbar example
  ([`6b08f7c`](https://github.com/bec-project/bec_widgets/commit/6b08f7cfb2115609a6dc6f681631ecfae23fa899))

### Testing

- **toolbar**: Blocking tests fixed
  ([`6ae33a2`](https://github.com/bec-project/bec_widgets/commit/6ae33a23a62eafb7c820e1fde9d6d91ec1796e55))


## v1.21.4 (2025-02-19)

### Bug Fixes

- **colors**: Pyqtgraph styling updated on the app level
  ([`ae18279`](https://github.com/bec-project/bec_widgets/commit/ae182796855719437bdf911c2e969e3f438d6982))

- **plot_base**: Mouse interactions default state fetch to toolbar
  ([`97c0ed5`](https://github.com/bec-project/bec_widgets/commit/97c0ed53df21053fef9811c3dea3b79020137030))

### Refactoring

- **plot_base**: Change the PlotWidget to GraphicalLayoutWidget
  ([`ff8e282`](https://github.com/bec-project/bec_widgets/commit/ff8e282034f0970b69cf0447fc5f88b4f30bf470))


## v1.21.3 (2025-02-19)

### Bug Fixes

- **bec_signal_proxy**: Unblock signal timer cleanup added
  ([`0addef5`](https://github.com/bec-project/bec_widgets/commit/0addef5f172a7cc1412ac146a6eec2a2caa8ad9c))


## v1.21.2 (2025-02-18)

### Bug Fixes

- **client_utils**: Autoupdate has correct propagation of BECDockArea to plugin repos
  ([`056731c`](https://github.com/bec-project/bec_widgets/commit/056731c9add7d92f7da7fa833343cf65e8f383a8))


## v1.21.1 (2025-02-17)

### Bug Fixes

- **bec_connector**: Workers stored in reference to not be cleaned up with garbage collector
  ([`383936f`](https://github.com/bec-project/bec_widgets/commit/383936ffc2bd7d2e088d3367c76b14efa3d1732c))


## v1.21.0 (2025-02-17)

### Features

- Generated form for scan metadata
  ([`1708bd4`](https://github.com/bec-project/bec_widgets/commit/1708bd405f86b1353828b01fbf5f98383a19ec2a))


## v1.20.0 (2025-02-06)

### Features

- **widget**: Add LogPanel widget
  ([`b3217b7`](https://github.com/bec-project/bec_widgets/commit/b3217b7ca5cabe8798f06787de4ae3f3ec1af3b6))

hopefully without segfaults - compared to first implementation: - explicitly set parent of all
  dialog components - try/except and log for redis new message callback - pass in ServiceStatusMixin
  and explicitly clean it up


## v1.19.2 (2025-02-06)

### Bug Fixes

- Cleanup timer in Minesweeper
  ([`fc6d7c0`](https://github.com/bec-project/bec_widgets/commit/fc6d7c0824be841f1bff23c8dd66b203f5798333))

- Mock QTimer, improve timeout message
  ([`fb05186`](https://github.com/bec-project/bec_widgets/commit/fb051865d5fe44150a9c3599f13e2473530970bc))


## v1.19.1 (2025-02-05)

### Bug Fixes

- **macos**: Suppress IMKClient warning on macos
  ([`5e3289f`](https://github.com/bec-project/bec_widgets/commit/5e3289f5bdd2af02423b9975749e53c011b8dcfa))


## v1.19.0 (2025-01-31)

### Bug Fixes

- Enable type checking for BECDispatcher in BECConnector
  ([`50a572d`](https://github.com/bec-project/bec_widgets/commit/50a572dacd5dfc29a9ecf1b567aac6822b632f60))

### Documentation

- Add docs for LogPanel
  ([`f219c6f`](https://github.com/bec-project/bec_widgets/commit/f219c6fb573cf42964f6a7c6f4a0b0b9946fb98d))

### Features

- **widget**: Add LogPanel widget
  ([`f048880`](https://github.com/bec-project/bec_widgets/commit/f0488802775401319a54a51d05a0ad534292af09))


## v1.18.1 (2025-01-30)

### Bug Fixes

- **signal_combo_box**: Added missing plugin modules for signal line_edit/combobox
  ([`db70442`](https://github.com/bec-project/bec_widgets/commit/db70442cc21247d20e6f6ad78ad0e1d3aca24bf7))

### Documentation

- Add screenshots for device and signal input
  ([`f0c4efe`](https://github.com/bec-project/bec_widgets/commit/f0c4efefa03bf36ae57bf1a17f6a1b2e4d32c6c4))


## v1.18.0 (2025-01-30)

### Bug Fixes

- **generate_cli**: Widgets can be tagged with RPC=False, then they are excluded from client.py for
  RPC
  ([`48fc63d`](https://github.com/bec-project/bec_widgets/commit/48fc63d83e26889843b09b1eb4792612b53200ec))

### Build System

- Pyqt6 support dropped
  ([`a20935e`](https://github.com/bec-project/bec_widgets/commit/a20935e8625a9490e6c451a3b4012476e19317e5))

### Continuous Integration

- Fix formatter 2024 versions
  ([`4f8e683`](https://github.com/bec-project/bec_widgets/commit/4f8e6835fe2312151dc2b40f0ab9eb50a9173f7c))

### Features

- **plot_base_next_gen**: New type of plot base inherited from QWidget
  ([`e7c9729`](https://github.com/bec-project/bec_widgets/commit/e7c97290cd783d19128625567835d7ae9a414989))


## v1.17.2 (2025-01-28)

### Bug Fixes

- **widget_state_manager**: Skip QLabel saving; skip_setting property widget excluded from INI;
  stored=False property excluded from INI
  ([`b2b0450`](https://github.com/bec-project/bec_widgets/commit/b2b0450bcb07c974e5f8002e084b350599c32d39))


## v1.17.1 (2025-01-26)

### Bug Fixes

- **bec_signal_proxy**: Timeout for blocking implemented
  ([`6f2f2aa`](https://github.com/bec-project/bec_widgets/commit/6f2f2aa06ae9b50f0451029caa1d8d83890a5b30))


## v1.17.0 (2025-01-23)

### Bug Fixes

- Focus policy and tab order for positioner_box_2d
  ([`6df5710`](https://github.com/bec-project/bec_widgets/commit/6df57103bb57c97bedda570b07a31a3cc6e57d5d))

### Documentation

- Add documentation for 2D positioner box
  ([`9a8cc31`](https://github.com/bec-project/bec_widgets/commit/9a8cc31f6c1fa5595f73c2a60372ef10d4c8eabb))

### Features

- **widget**: Add 2d positioner box widget
  ([`d2ffddb`](https://github.com/bec-project/bec_widgets/commit/d2ffddb6d8d2473d8718f5aa650559902067ff12))

### Refactoring

- Move positioner_box and line into submodule
  ([`2419521`](https://github.com/bec-project/bec_widgets/commit/2419521f5f05d8ff8ce975219629f77efb7fe6be))

PositionerBox and PositionerControlLine are now exported from from
  bec_widgets.widgets.control.device_control.positioner_box, removing one level of hierarchy

- Move positioner_box logic to base class
  ([`3770db5`](https://github.com/bec-project/bec_widgets/commit/3770db51be68a5f3fa65e0a67a4ed3efd1c7d6fe))


## v1.16.5 (2025-01-22)

### Bug Fixes

- **cli**: Server log level info and error
  ([`df961a9`](https://github.com/bec-project/bec_widgets/commit/df961a9b885fa996e0ef44a36c937690670637c8))

- **error_popups**: Errors in SafeProperty and in SafeSlot are always logged, even with error
  message popup enabled
  ([`219d43d`](https://github.com/bec-project/bec_widgets/commit/219d43d325260569e17a8eb7d56f63267d6e9649))


## v1.16.4 (2025-01-21)

### Bug Fixes

- Make combo box plugin files conform to autogen name
  ([`141e1a3`](https://github.com/bec-project/bec_widgets/commit/141e1a34c999756adc0f00f6a989251ba24cf42c))


## v1.16.3 (2025-01-20)

### Bug Fixes

- **error_popups**: Logger message in SafeSlot for errors; identification in error log from which
  property or signal errors comes from
  ([`02a4862`](https://github.com/bec-project/bec_widgets/commit/02a4862afdbbb5d343f798a086395e1596d1239a))

### Testing

- **error_popups**: Safeslot tests adjusted; tests extended to cover SafeProperty
  ([`dfa2908`](https://github.com/bec-project/bec_widgets/commit/dfa2908c3de39802d40a2dee3e77cd5ca2ccad3b))


## v1.16.2 (2025-01-20)

### Bug Fixes

- **widget_io**: Toggleswitchhandler added
  ([`889ea86`](https://github.com/bec-project/bec_widgets/commit/889ea8629fabdc8afe2211103f8b63dfa52cc262))


## v1.16.1 (2025-01-16)

### Bug Fixes

- **error_popups**: Safeproperty logger import fixed
  ([`b40d2c5`](https://github.com/bec-project/bec_widgets/commit/b40d2c5f0b55853323b1c71d90b3d91c4b41140f))


## v1.16.0 (2025-01-14)

### Bug Fixes

- **e2e**: Num of elements to wait for scan fixed to steps requested in the scan
  ([`0fd5dd5`](https://github.com/bec-project/bec_widgets/commit/0fd5dd5a264beb93690365ad8befa34cfdd296d0))

- **toolbar**: Adjusted to future plot base
  ([`508abfa`](https://github.com/bec-project/bec_widgets/commit/508abfa8a5a31829bdfd5853e967f5ac668d8d8d))

### Features

- **modular_toolbar**: Context menu and action bundles
  ([`001e6fc`](https://github.com/bec-project/bec_widgets/commit/001e6fc807667187807656a55ab58e3b2f17c9ca))


## v1.15.1 (2025-01-13)

### Bug Fixes

- **error_popups**: Safeproperty wrapper extended to catch more errors and not crash Designer
  ([`3b04b98`](https://github.com/bec-project/bec_widgets/commit/3b04b985b66a7237703a87f6a53610171eb9ffa5))


## v1.15.0 (2025-01-10)

### Features

- **widget_state_manager**: Example app added
  ([`a00d368`](https://github.com/bec-project/bec_widgets/commit/a00d368c25a19b04d6fbc8a07cff330d1a232e21))

- **widget_state_manager**: State manager for single widget
  ([`01b4608`](https://github.com/bec-project/bec_widgets/commit/01b4608331f375aeeeb692328b693f2d2802dc9c))


## v1.14.1 (2025-01-10)

### Bug Fixes

- Cast spinner widget angle to int when using for arc
  ([`fa9ecaf`](https://github.com/bec-project/bec_widgets/commit/fa9ecaf43347f6a07f86075d7ea54463684344f1))


## v1.14.0 (2025-01-09)

### Documentation

- Add docs for games/minesweeper
  ([`e2c7dc9`](https://github.com/bec-project/bec_widgets/commit/e2c7dc98d2f1c627fcc1aac045fa32dc94057bb0))

### Features

- **widget**: Make Minesweeper into BEC widget
  ([`507d46f`](https://github.com/bec-project/bec_widgets/commit/507d46f88bd06a3e77b1e60a6ce56c80f622cb6c))

- **widgets**: Added minesweeper widget
  ([`57dc1a3`](https://github.com/bec-project/bec_widgets/commit/57dc1a3afc60b6c27b42c258a6fd1ea1ddb24637))


## v1.13.0 (2025-01-09)

### Bug Fixes

- Add .windows property to keep track of top level windows, ensure all windows are shown/hidden
  ([`48c140f`](https://github.com/bec-project/bec_widgets/commit/48c140f937395f88ecf662e144b452a35b34ebb6))

- Bec-gui-server script: fix logic with __name__ == '__main__'
  ([`6f2eb6b`](https://github.com/bec-project/bec_widgets/commit/6f2eb6b4cd920002449039da637945aae62eff88))

When started with "bec-gui-server" entry point, __name__ is "bec_widgets.cli.server". When started
  with "python -m bec_widgets.cli.server", __name__ is "__main__". So, better to not rely on
  __name__ at all.

- Determine default figure since the beginning
  ([`271a4a2`](https://github.com/bec-project/bec_widgets/commit/271a4a24e7de2101d63827e314bfdf3fa13d2f19))

- Do not display error popup if command is executed via RPC
  ([`52c5286`](https://github.com/bec-project/bec_widgets/commit/52c5286d64e9d14ce10baadbcf66aac77497faf7))

- Prevent infinite recursion in show/hide methods
  ([`1b03ded`](https://github.com/bec-project/bec_widgets/commit/1b03ded906a730a3890e03c31137519ebbcdf46d))

- Prevent top-level dock areas to be destroyed with [X] button
  ([`09cb08a`](https://github.com/bec-project/bec_widgets/commit/09cb08a233451c7d0c42aee6efdd8cad84bf8df7))

- Remove useless class member
  ([`42fd78d`](https://github.com/bec-project/bec_widgets/commit/42fd78df40f78d4116f48d1791d33698fe2d61e5))

- Set minimum size hint on BECDockArea
  ([`2742a3c`](https://github.com/bec-project/bec_widgets/commit/2742a3c6cf305c2fa1815c5dcae800999bf06d28))

- Simplify AutoUpdate code thanks to threadpool executor in BEC Connector
  ([`1b03825`](https://github.com/bec-project/bec_widgets/commit/1b0382524f3d7d871cc165ce6f87cdc5efbb2495))

- Tests: rename fixtures and add 'connected_client_gui_obj'
  ([`955cc64`](https://github.com/bec-project/bec_widgets/commit/955cc64257aaba49c13b7e781ff295eba456e0ee))

- Use generator exec feature of BEC Connector to remove the AutoUpdate thread+queue
  ([`c405421`](https://github.com/bec-project/bec_widgets/commit/c405421db9a2c668c8e16fc1dcc74b2f9807ca89))

- Use specified timeout in _run_rpc
  ([`bdb2520`](https://github.com/bec-project/bec_widgets/commit/bdb25206d9cbcb8a6a8b55d73d89bb29a4158fc8))

### Build System

- Fixed pytest bec dependency
  ([`bd54142`](https://github.com/bec-project/bec_widgets/commit/bd5414288c189d82a2c3dce1a14e996db44d69d6))

### Continuous Integration

- Install pytest plugin from specified repo, not pypi
  ([`95f6a7c`](https://github.com/bec-project/bec_widgets/commit/95f6a7ceb721581ebe8bc783e5aa8fd5622d0085))

### Features

- Add "new()" command to create new dock area windows from client
  ([`bde5618`](https://github.com/bec-project/bec_widgets/commit/bde561869951baec967c603d15dbfb90c31a0f8f))

- Add '.delete()' method to BECDockArea, make main window undeletable
  ([`92b8020`](https://github.com/bec-project/bec_widgets/commit/92b802021f60ec88c81be55e5ed39d90a8b05261))

- Add test for BECGuiClient features .new, .delete, .show, .hide, .close
  ([`0ff0c06`](https://github.com/bec-project/bec_widgets/commit/0ff0c06bd1696920eb716768fc5a201b67e2ab51))

- **widget_io**: General change signal for supported widgets
  ([`54e64c9`](https://github.com/bec-project/bec_widgets/commit/54e64c9f10155c9cb6c77b6c18d45f65bac09f1e))

### Refactoring

- Becguiclientmixin -> BECGuiClient
  ([`809e654`](https://github.com/bec-project/bec_widgets/commit/809e65408717aabfabaf9c9f5a34f907ced106e1))

- Mixin class was only used with BECDockArea, now it is a class by itself which represents the
  client object connected to the GUI server ; ".main" is the dock area of the main window - Enhanced
  "wait_for_server" - ".selected_device" is stored in Redis, to allow server-side to know about the
  auto update configuration instead of keeping it on client

- Move RPC-related classes and modules to 'rpc' directory
  ([`5c83702`](https://github.com/bec-project/bec_widgets/commit/5c83702382f5b66a75aec9243d08774a30f88088))

This allows to break circular import, too

- **rpc,client_utils**: Minor cleanup and type hint improvements
  ([`1c8b06c`](https://github.com/bec-project/bec_widgets/commit/1c8b06cbe6a0e78bb60c8ef68f26b00130f04910))


## v1.12.0 (2024-12-12)

### Features

- **safe_property**: Added decorator to handle errors in Property decorator from qt to not crash
  designer
  ([`e380489`](https://github.com/bec-project/bec_widgets/commit/e38048964f942f9f4edba225835ad0a937503dd4))


## v1.11.0 (2024-12-11)

### Features

- **collapsible_panel_manager**: Panel manager to handle collapsing and expanding widgets from the
  main widget added
  ([`a434d3e`](https://github.com/bec-project/bec_widgets/commit/a434d3ee574081356c32c096d2fd61f641e04542))

### Testing

- **collapsible_panel_manager**: Fixture changed to not use .show()
  ([`ff654b5`](https://github.com/bec-project/bec_widgets/commit/ff654b56ae98388a2b707c040d51220be6cbce13))


## v1.10.0 (2024-12-10)

### Features

- **layout_manager**: Grid layout manager widget
  ([`17a63e3`](https://github.com/bec-project/bec_widgets/commit/17a63e3b639ecf6b41c379717d81339b04ef10f8))


## v1.9.1 (2024-12-10)

### Bug Fixes

- **designer**: General way to find python lib on linux
  ([`6563abf`](https://github.com/bec-project/bec_widgets/commit/6563abfddc9fc9baba6769022d6925545decdba9))


## v1.9.0 (2024-12-10)

### Features

- **side_menu**: Side menu with stack widget added
  ([`c7d7c6d`](https://github.com/bec-project/bec_widgets/commit/c7d7c6d9ed7c2dcc42b33fcd590f1f27499322c1))

### Testing

- **side_panel**: Tests added
  ([`9b95b5d`](https://github.com/bec-project/bec_widgets/commit/9b95b5d6164ff42673dbbc3031e5b1f45fbcde0a))


## v1.8.0 (2024-12-10)

### Features

- **modular_toolbar**: Material icons can be added/removed/hide/show/update dynamically
  ([`a55134c`](https://github.com/bec-project/bec_widgets/commit/a55134c3bfcbda6dc2d33a17cf5a83df8be3fa7f))

- **modular_toolbar**: Orientation setting
  ([`5fdb232`](https://github.com/bec-project/bec_widgets/commit/5fdb2325ae970a7ecf4e2f4960710029891ab943))

- **round_frame**: Rounded frame for plot widgets and contrast adjustments
  ([`6a36ca5`](https://github.com/bec-project/bec_widgets/commit/6a36ca512d88f2b4fe916ac991e4f17ae0baffab))

### Testing

- **modular_toolbar**: Tests added
  ([`9370351`](https://github.com/bec-project/bec_widgets/commit/9370351abbd7a151065ea9300c500d5bea8ee4f6))


## v1.7.0 (2024-12-02)

### Bug Fixes

- **tests**: Add test for Console widget
  ([`da579b6`](https://github.com/bec-project/bec_widgets/commit/da579b6d213bcdf28c40c1a9e4e2535fdde824fb))

### Features

- **console**: Add "prompt" signal to inform when shell is at prompt
  ([`3aeb0b6`](https://github.com/bec-project/bec_widgets/commit/3aeb0b66fbeb03d3d0ee60e108cc6b98fd9aa9b9))

- **console**: Add 'terminate' and 'send_ctrl_c' methods to Console
  ([`02086ae`](https://github.com/bec-project/bec_widgets/commit/02086aeae09233ec4e6ccc0e6a17f2b078d500b8))

.terminate() ends the started process, sending SIGTERM signal. If process is not dead after optional
  timeout, SIGKILL is sent. .send_ctrl_c() sends SIGINT to the child process, and waits for prompt
  until optional timeout is reached. Timeouts raise 'TimeoutError' exception.


## v1.6.0 (2024-11-27)

### Bug Fixes

- Add back accidentally removed variables
  ([`e998352`](https://github.com/bec-project/bec_widgets/commit/e9983521ed2a1c04af048a55ece70a1943a84313))

- Differentiate click and drag for DeviceItem, adapt tests accordingly
  ([`cffcdf2`](https://github.com/bec-project/bec_widgets/commit/cffcdf292363249bcc7efa9d130431d0bc727fda))

This fixes the blocking "QDrag.exec_()" on Linux, indeed before the drag'n'drop operation was
  started with a simple click and it was waiting for drop forever. Now there are 2 different cases,
  click or drag'n'drop - the drag'n'drop test actually moves the mouse and releases the button.

- Do not quit automatically when last window is "closed"
  ([`96e255e`](https://github.com/bec-project/bec_widgets/commit/96e255e4ef394eb79006a66d13e06775ae235667))

Qt confuses closed and hidden

- No need to call inspect.signature - it can fail on methods coming from C (like Qt methods)
  ([`6029246`](https://github.com/bec-project/bec_widgets/commit/60292465e9e52d3248ae681c68c07298b9b3ce14))

- **rpc**: Gui hide/show also hide/show all floating docks
  ([`c27d058`](https://github.com/bec-project/bec_widgets/commit/c27d058b01fe604eccec76454e39360122e48515))

- **server**: Use dock area by default
  ([`2fe7f5e`](https://github.com/bec-project/bec_widgets/commit/2fe7f5e1510a5ea72676045e6ea3485e6b11c220))

- **tests**: Make use of BECDockArea with client mixin to start server and use it in tests
  ([`da18c2c`](https://github.com/bec-project/bec_widgets/commit/da18c2ceecf9aeaf0e0ea9b78f4c867b27b9c314))

Depending on the test, auto-updates are enabled or not.

### Features

- '._auto_updates_enabled' attribute can be used to activate auto updates installation in
  BECDockArea
  ([`31d8703`](https://github.com/bec-project/bec_widgets/commit/31d87036c9801e639a7ca6fc003c90e0c4edb19d))

- Add '--hide' argument to BEC GUI server
  ([`1f60fec`](https://github.com/bec-project/bec_widgets/commit/1f60fec7201ed252d7e49bf16f2166ee7f6bed6a))

- Add main window container widget
  ([`f80ec33`](https://github.com/bec-project/bec_widgets/commit/f80ec33ae5a261dbcab901ae30f4cc802316e554))

- Add rpc_id member to client objects
  ([`3ba0b1d`](https://github.com/bec-project/bec_widgets/commit/3ba0b1daf5b83da840e90fbbc063ed7b86ebe99b))

- Asynchronous .start() for GUI
  ([`2047e48`](https://github.com/bec-project/bec_widgets/commit/2047e484d5a4b2f5ea494a1e49035b35b1bbde35))

- Do not take focus when GUI is loaded
  ([`1f71d8e`](https://github.com/bec-project/bec_widgets/commit/1f71d8e5eded9952f9b34bfc427e2ff44cf5fc18))

- **client**: Add show()/hide() methods to "gui" object
  ([`e68e2b5`](https://github.com/bec-project/bec_widgets/commit/e68e2b5978339475b97555c3e20795807932fbc9))

- **server**: Add main window, with proper gui_id derived from given id
  ([`daf6ea0`](https://github.com/bec-project/bec_widgets/commit/daf6ea0159c9ffc7b53bb7ae6b9abc16a302972c))


## v1.5.3 (2024-11-21)

### Bug Fixes

- **alignment_1d**: Fix imports after widget module refactor
  ([`e71e3b2`](https://github.com/bec-project/bec_widgets/commit/e71e3b2956feb3f3051e538432133f6e85bbd5a8))

### Continuous Integration

- Fix ci syntax for package-dep-job
  ([`6e39bdb`](https://github.com/bec-project/bec_widgets/commit/6e39bdbf53b147c8ff163527b45691835ce9a2eb))


## v1.5.2 (2024-11-18)

### Bug Fixes

- Support for bec v3
  ([`746359b`](https://github.com/bec-project/bec_widgets/commit/746359b2cc07a317473907adfcabbe5fe5d1b64c))


## v1.5.1 (2024-11-14)

### Bug Fixes

- **plugin_utils**: Plugin utils are able to detect classes for plugin creation based on class
  attribute rather than if it is top level widget
  ([`7a1b874`](https://github.com/bec-project/bec_widgets/commit/7a1b8748a433f854671ac95f2eaf4604e6b8df20))

### Refactoring

- **widgets**: Widget module structure reorganised
  ([`aab0229`](https://github.com/bec-project/bec_widgets/commit/aab0229a4067ad626de919e38a5c8a2e9e7b03c2))


## v1.5.0 (2024-11-12)

### Bug Fixes

- **crosshair**: Crosshair adapted for multi waveform widget
  ([`0cd85ed`](https://github.com/bec-project/bec_widgets/commit/0cd85ed9fa5b67a6ecce89985cd4f54b7bbe3a4b))

### Documentation

- **multi_waveform**: Docs added
  ([`42d4f18`](https://github.com/bec-project/bec_widgets/commit/42d4f182f790a97687ca3b6d0e72866070a89767))

### Features

- **multi-waveform**: New widget added
  ([`f3a39a6`](https://github.com/bec-project/bec_widgets/commit/f3a39a69e29d490b3023a508ced18028c4205772))


## v1.4.1 (2024-11-12)

### Bug Fixes

- **positioner_box**: Adjusted default signals
  ([`8e5c0ad`](https://github.com/bec-project/bec_widgets/commit/8e5c0ad8c8eff5a9308169bc663d2b7230f0ebb1))


## v1.4.0 (2024-11-11)

### Bug Fixes

- **crosshair**: Label of coordinates of TextItem displays numbers in general format
  ([`11e5937`](https://github.com/bec-project/bec_widgets/commit/11e5937ae0f3c1413acd4e66878a692ebe4ef7d0))

- **crosshair**: Label of coordinates of TextItem is updated according to the current theme of qapp
  ([`4f31ea6`](https://github.com/bec-project/bec_widgets/commit/4f31ea655cf6190e141e6a2720a2d6da517a2b5b))

- **crosshair**: Log is separately scaled for backend logic and for signal emit
  ([`b2eb71a`](https://github.com/bec-project/bec_widgets/commit/b2eb71aae0b6a7c82158f2d150ae1e31411cfdeb))

### Features

- **crosshair**: Textitem to display crosshair coordinates
  ([`035136d`](https://github.com/bec-project/bec_widgets/commit/035136d5171ec5f4311d15a9aa5bad2bdbc1f6cb))

### Testing

- **crosshair**: Tests extended
  ([`64df805`](https://github.com/bec-project/bec_widgets/commit/64df805a9ed92bb97e580ac3bc0a1bbd2b1cb81e))


## v1.3.3 (2024-11-07)

### Bug Fixes

- **scan_control**: Devicelineedit kwargs readings changed to get name of the positioner
  ([`5fabd4b`](https://github.com/bec-project/bec_widgets/commit/5fabd4bea95bafd2352102686357cc1db80813fd))

### Documentation

- Update outdated text in docs
  ([`4f0693c`](https://github.com/bec-project/bec_widgets/commit/4f0693cae34b391d75884837e1ae6353a0501868))


## v1.3.2 (2024-11-05)

### Bug Fixes

- **plot_base**: Legend text color is changed when changing dark-light theme
  ([`2304c9f`](https://github.com/bec-project/bec_widgets/commit/2304c9f8497c1ab1492f3e6690bb79b0464c0df8))

### Build System

- Pyside6 version fixed 6.7.2
  ([`c6e48ec`](https://github.com/bec-project/bec_widgets/commit/c6e48ec1fe5aaee6a7c7a6f930f1520cd439cdb2))


## v1.3.1 (2024-10-31)

### Bug Fixes

- **ophyd_kind_util**: Kind enums are imported from the bec widget util class
  ([`940ee65`](https://github.com/bec-project/bec_widgets/commit/940ee6552c1ee8d9b4e4a74c62351f2e133ab678))


## v1.3.0 (2024-10-30)

### Bug Fixes

- **colors**: Extend color map validation for matplotlib and colorcet maps (if available)
  ([`14dd8c5`](https://github.com/bec-project/bec_widgets/commit/14dd8c5b2947c92f6643b888d71975e4e8d4ee88))

### Features

- **colormap_button**: Colormap button with menu to select colormap filtered by the colormap type
  ([`b039933`](https://github.com/bec-project/bec_widgets/commit/b039933405e2fbe92bd81bd0748e79e8d443a741))


## v1.2.0 (2024-10-25)

### Features

- **colors**: Evenly spaced color generation + new golden ratio calculation
  ([`40c9fea`](https://github.com/bec-project/bec_widgets/commit/40c9fea35f869ef52e05948dd1989bcd99f602e0))

### Refactoring

- Add bec_lib version to statusbox
  ([`5d4b86e`](https://github.com/bec-project/bec_widgets/commit/5d4b86e1c6e1800051afce4f991153e370767fa6))


## v1.1.0 (2024-10-25)

### Features

- Add filter i/o utility class
  ([`0350833`](https://github.com/bec-project/bec_widgets/commit/0350833f36e0a7cadce4173f9b1d1fbfdf985375))

### Refactoring

- Allow to set selection in DeviceInput; automatic update of selection on device config update;
  cleanup
  ([`5eb15b7`](https://github.com/bec-project/bec_widgets/commit/5eb15b785f12e30eb8ccbc56d4ad9e759a4cf5eb))

- Cleanup, added device_signal for signal inputs
  ([`6fb2055`](https://github.com/bec-project/bec_widgets/commit/6fb20552ff57978f4aeb79fd7f062f8d6b5581e7))

- Do not flush selection upon receiving config update; allow widgetIO to receive kwargs to be able
  to use get_value to receive string instead of int for QComboBox
  ([`91959e8`](https://github.com/bec-project/bec_widgets/commit/91959e82de8586934af3ebb5aaa0923930effc51))

### Testing

- **scan_control**: Tests added for grid_scan to ensure scan_args signal validity
  ([`acb7902`](https://github.com/bec-project/bec_widgets/commit/acb79020d4be546efc001ff47b6f5cdba2ee9375))


## v1.0.2 (2024-10-22)

### Bug Fixes

- **scan_control**: Scan args signal fixed to emit list instead of hardcoded structure
  ([`4f5448c`](https://github.com/bec-project/bec_widgets/commit/4f5448cf51a204e077af162c7f0aed1f1a60e57a))


## v1.0.1 (2024-10-22)

### Bug Fixes

- **waveform**: Added support for live_data and data access
  ([`7469c89`](https://github.com/bec-project/bec_widgets/commit/7469c892c8076fc09e61f173df6920c551241cec))


## v1.0.0 (2024-10-18)

### Bug Fixes

- **crosshair**: Downsample clear markers
  ([`f9a889f`](https://github.com/bec-project/bec_widgets/commit/f9a889fc6d380b9e587edcb465203122ea0bffc1))

### Features

- Ability to disable scatter from waveform & compatible crosshair with down sampling
  ([`2ab12ed`](https://github.com/bec-project/bec_widgets/commit/2ab12ed60abb995abc381d9330fdcf399796d9e5))


## v0.119.0 (2024-10-17)

### Bug Fixes

- Alignment 1D update, make app window a main window (in .ui file)
  ([`0015f0e`](https://github.com/bec-project/bec_widgets/commit/0015f0e2d62adc02d3ef334e1f6dbb2d0288fec6))

- Fix syntax due to change of api for simulated devices
  ([`19f4e40`](https://github.com/bec-project/bec_widgets/commit/19f4e407e00ee242973ca4c3f90e4e41a4d3e315))

- Remove wrongly scoped test
  ([`a23841b`](https://github.com/bec-project/bec_widgets/commit/a23841b2553dc7162da943715d58275c7dc39ed9))

- Rename 'compact' property -> 'compact_view'
  ([`6982711`](https://github.com/bec-project/bec_widgets/commit/6982711fea5fb8a73845ed7c0692e3ec53ef7871))

- Set (Minimum, Fixed) size policy on Stop button
  ([`523cc43`](https://github.com/bec-project/bec_widgets/commit/523cc435725b10b7d59a4477a1aaa24a1f3e37a2))

### Features

- Add 'expand_popup' property to CompactPopupWidget
  ([`e4121a0`](https://github.com/bec-project/bec_widgets/commit/e4121a01cb6b8d496e630cd43bc642b994b8f310))

This property tells if expand should show a popup (by default), or if the widget should expand
  in-place

- Emit 'device_selected' and 'scan_axis' from scan control widget
  ([`0b9b1a3`](https://github.com/bec-project/bec_widgets/commit/0b9b1a3c89a98505079f7d4078915b7bbfaa1e23))

- New 'device_selected' signals to ScanControl, ScanGroupBox, DeviceLineEdit
  ([`9801d27`](https://github.com/bec-project/bec_widgets/commit/9801d2769eb0ee95c94ec0c011e1dac1407142ae))

- New PositionerGroup widget
  ([`af9655d`](https://github.com/bec-project/bec_widgets/commit/af9655de0c541092437accfbaa779628a2f48ccb))

- Positionerbox with a popup view
  ([`2615787`](https://github.com/bec-project/bec_widgets/commit/261578796f1de8ca9cab9b91659bc1484f7aa89d))

### Refactoring

- Move add/remove bundle to scan group box
  ([`e3d0a7b`](https://github.com/bec-project/bec_widgets/commit/e3d0a7bbf9918dc16eb7227a178c310256ce570d))

- Redesign of scan selection and scan control boxes
  ([`a69d287`](https://github.com/bec-project/bec_widgets/commit/a69d2870e2b3539739781d741b27b8599c0f4abd))


## v0.118.0 (2024-10-13)

### Documentation

- **sphinx-build**: Adjusted pyside verion
  ([`b236951`](https://github.com/bec-project/bec_widgets/commit/b23695167ab969f754a058ffdccca2b40f00a008))

### Features

- **image**: Image widget can take data from monitor_1d endpoint
  ([`9ef1d1c`](https://github.com/bec-project/bec_widgets/commit/9ef1d1c9ac2178d9fa2e655942208f8abbdf5c1b))


## v0.117.1 (2024-10-11)

### Bug Fixes

- **FPS**: Qtimer cleanup leaking
  ([`3a22392`](https://github.com/bec-project/bec_widgets/commit/3a2239278075de7489ad10a58c31d7d89715e221))


## v0.117.0 (2024-10-11)

### Features

- **utils**: Fps counter utility based on the viewBox updates, integrated to waveform and image
  widget
  ([`8c5ef26`](https://github.com/bec-project/bec_widgets/commit/8c5ef268430d5243ac05fcbbdb6b76ad24ac5735))


## v0.116.0 (2024-10-11)

### Build System

- Fix PySide6 to 6.7.2
  ([`908dbc1`](https://github.com/bec-project/bec_widgets/commit/908dbc1760da5b323722207163f00850b84fb90b))

### Features

- Adapt BECQueue and BECStatusBox widgets to use CompactPopupWidget
  ([`94ce92f`](https://github.com/bec-project/bec_widgets/commit/94ce92f5b054d25ea3bb7976c1f75e14b78b9edc))

- Add 'CompactPopupWidget' container widget
  ([`49268e3`](https://github.com/bec-project/bec_widgets/commit/49268e3829406d70b09e4d88989812f5578e46f4))

Makes it easy to write widgets which can have a compact representation with LED-like global state
  indicator, with the possibility to display a popup dialog with more complete UI

- Ui changes to have top toolbar with compact popup widgets (fix issue #360)
  ([`499b6b9`](https://github.com/bec-project/bec_widgets/commit/499b6b9a12efd931b5728b519404c41a7e29e4d6))


## v0.115.0 (2024-10-08)

### Bug Fixes

- Adjust bec_qthemes dependency
  ([`b207e45`](https://github.com/bec-project/bec_widgets/commit/b207e45a67818ee061272ce00a09fe7ea31cd1ba))

- Make Alignment1D a MainWindow as it is an application
  ([`c5e9ed6`](https://github.com/bec-project/bec_widgets/commit/c5e9ed6e422acb908e1ada32822f5d7cc256ade7))

### Features

- Add bec-app script to launch applications
  ([`8bf4842`](https://github.com/bec-project/bec_widgets/commit/8bf48427884338672a8e3de3deb20439b0bfdf99))


## v0.114.0 (2024-10-02)

### Bug Fixes

- Prevent exception when empty string updates are coming from widget
  ([`04cfb1e`](https://github.com/bec-project/bec_widgets/commit/04cfb1edf19437d54f07b868bcf3cfc2a35fd3bc))

- Use new 'scan_axis' signal, to set_x and select x axis on waveform
  ([`efa2763`](https://github.com/bec-project/bec_widgets/commit/efa276358b0f5a45cce9fa84fa5f9aafaf4284f7))

Fixes #361, do not try to change x axis when not permitted

### Features

- New 'scan_axis' signal
  ([`f084e25`](https://github.com/bec-project/bec_widgets/commit/f084e2514bc9459cccaa951b79044bc25884e738))

Signal is emitted before "scan_started", to inform about scan positioner and (start, stop)
  positions. In case of multiple bundles, the signal is emitted multiple times.


## v0.113.0 (2024-10-02)

### Bug Fixes

- Add is_log checks and functionality to plot_indicator_items
  ([`0f9953e`](https://github.com/bec-project/bec_widgets/commit/0f9953e8fdcf3f9b5a09f994c69edb6b34756df9))

### Features

- Add first draft for alignment_1d GUI
  ([`63c24f9`](https://github.com/bec-project/bec_widgets/commit/63c24f97a355edaa928b6e222909252b276bcada))

- Add move to position button to lmfit dialog
  ([`281cb27`](https://github.com/bec-project/bec_widgets/commit/281cb27d8b5433e27a7ba0ca0a19e4b45b9c544f))

### Refactoring

- Add proxy to waveform to limit the dap_request frequency
  ([`5c74037`](https://github.com/bec-project/bec_widgets/commit/5c740371d86d9b1b341bc3c4d8bdf62027aa089b))

- Allow hiding of arg/kwarg boxes
  ([`efe90eb`](https://github.com/bec-project/bec_widgets/commit/efe90eb163e2123a5b4d0bb59f66025a569336ad))

- Linear_region_selector accepts log_x data
  ([`7cc0726`](https://github.com/bec-project/bec_widgets/commit/7cc07263982a171744ff87adb10ea77585764b71))

- Update dap_model also if x and y axis are selected
  ([`28ee385`](https://github.com/bec-project/bec_widgets/commit/28ee3856be2c47a63182b16454ece37a0ec04811))

- Use accent colors for bec_status_box icons; closes #338
  ([`e039304`](https://github.com/bec-project/bec_widgets/commit/e039304fd3ee03dc4a3fa22a69c207139e0c0d28))

- Various minor improvements for the alignment gui
  ([`f554f3c`](https://github.com/bec-project/bec_widgets/commit/f554f3c1672c4fe32968a5991dc98802556a6f3b))

### Testing

- Add tests for scan_status_callback
  ([`dc0c825`](https://github.com/bec-project/bec_widgets/commit/dc0c825fd594c093a24543ff803d6c6564010e92))


## v0.112.1 (2024-09-19)

### Bug Fixes

- Test e2e dap wait_for_fit
  ([`b2f7d3c`](https://github.com/bec-project/bec_widgets/commit/b2f7d3c5f3f4bf00cc628f788e2c278ebb5688ae))

### Documentation

- **dap_combo_box**: Updated screenshot
  ([`e3b5e33`](https://github.com/bec-project/bec_widgets/commit/e3b5e338bfaec276979183fb6d79ab41a7ca21e1))

- **device_box**: Updated screenshot
  ([`c8e614b`](https://github.com/bec-project/bec_widgets/commit/c8e614b575b48be788a6389a7aa0cfa033d86ab8))


## v0.112.0 (2024-09-17)

### Features

- Console: various improvements, auto-adapt rows to widget size, Qt Designer plugin
  ([`286ad71`](https://github.com/bec-project/bec_widgets/commit/286ad7196b0b8562d648fb304eab7d759b6a959b))


## v0.111.0 (2024-09-17)

### Bug Fixes

- **generate_cli**: Fixed type annotations
  ([`d3c1a1b`](https://github.com/bec-project/bec_widgets/commit/d3c1a1b2edcba7afea9d369820fa7974ac29c333))

- **palette viewer**: Fixed background for tool tip
  ([`9045323`](https://github.com/bec-project/bec_widgets/commit/9045323049d2a39c36fc8845f3b2883d6933436b))

- **position_indicator**: Fixed user access
  ([`dd932dd`](https://github.com/bec-project/bec_widgets/commit/dd932dd8f3910ab67ec8403124f4e176d048e542))

- **positioner_box**: Visual improvements to the positioner_box and positioner_control_line
  ([`7ea4a48`](https://github.com/bec-project/bec_widgets/commit/7ea4a482e7cd9499a7268ac887b345cab01632aa))

### Documentation

- **position_indicator**: Updated position indicator documentation and added designer properties
  ([`60f7d54`](https://github.com/bec-project/bec_widgets/commit/60f7d54e2b4c3129de6c95729b8b4aea1757174f))

### Features

- **position_indicator**: Improved design and added more customization options
  ([`d15b222`](https://github.com/bec-project/bec_widgets/commit/d15b22250fbceb708d89872c0380693e04acb107))


## v0.110.0 (2024-09-12)

### Features

- **palette_viewer**: Added widget to display the current palette and accent colors
  ([`a8576c1`](https://github.com/bec-project/bec_widgets/commit/a8576c164cad17746ec4fcd5c775fb78f70c055c))


## v0.109.1 (2024-09-09)

### Bug Fixes

- Refactor textbox widget, remove inheritance, adhere to bec style; closes #324
  ([`b0d786b`](https://github.com/bec-project/bec_widgets/commit/b0d786b991677c0846a0c6ba3f2252d48d94ccaa))


## v0.109.0 (2024-09-06)

### Bug Fixes

- **theme**: Fixed theme access for themecontainer
  ([`de303f0`](https://github.com/bec-project/bec_widgets/commit/de303f0227fc9d3a74a0410f1e7999ac5132273c))

### Features

- **accent colors**: Added helper function to get all accent colors
  ([`84a59f7`](https://github.com/bec-project/bec_widgets/commit/84a59f70eed6d8a3c3aeeabc77a5f9ea4e864f61))


## v0.108.0 (2024-09-06)

### Documentation

- **progressbar**: Added docs
  ([`7d07cea`](https://github.com/bec-project/bec_widgets/commit/7d07cea946f9c884477b01bebfb60b332ff09e0a))

### Features

- **generate_cli**: Added support for property and qproperty setter
  ([`a52182d`](https://github.com/bec-project/bec_widgets/commit/a52182dca978833bfc3fad755c596d3a2ef45c42))

- **progressbar**: Added bec progressbar
  ([`f6d1d0b`](https://github.com/bec-project/bec_widgets/commit/f6d1d0bbe3ba30a3b7291cd36a1f7f8e6bd5b895))


## v0.107.0 (2024-09-06)

### Documentation

- Extend waveform docs
  ([`e6976dc`](https://github.com/bec-project/bec_widgets/commit/e6976dc15105209852090a00a97b7cda723142e9))

### Features

- Add roi select for dap, allow automatic clear curves on plot request
  ([`7bdca84`](https://github.com/bec-project/bec_widgets/commit/7bdca8431496fe6562d2c28f5a6af869d1a2e654))

### Refactoring

- Change style to bec_accent_colors
  ([`bd126dd`](https://github.com/bec-project/bec_widgets/commit/bd126dddbbec3e6c448cce263433d328d577c5c0))

### Testing

- Add tests, including extension to end-2-end test
  ([`b1aff6d`](https://github.com/bec-project/bec_widgets/commit/b1aff6d791ff847eb2f628e66ccaa4672fdeea08))


## v0.106.0 (2024-09-05)

### Features

- **plot_base**: Toggle to switch outer axes for plotting widgets
  ([`06d7741`](https://github.com/bec-project/bec_widgets/commit/06d7741622aea8556208cd17cae521c37333f8b6))

### Refactoring

- Use DAPComboBox in curve_dialog selection
  ([`998a745`](https://github.com/bec-project/bec_widgets/commit/998a7451335b1b35c3e18691d3bab8d882e2d30b))

### Testing

- Fix tests
  ([`6b15abc`](https://github.com/bec-project/bec_widgets/commit/6b15abcc73170cb49292741a619a08ee615e6250))


## v0.105.0 (2024-09-04)

### Features

- Add dap_combobox
  ([`cc691d4`](https://github.com/bec-project/bec_widgets/commit/cc691d4039bde710e78f362d2f0e712f9e8f196f))

### Refactoring

- Cleanup and renaming of slot/signals
  ([`0fd5cee`](https://github.com/bec-project/bec_widgets/commit/0fd5cee77611b6645326eaefa68455ea8de26597))

- **logger**: Changed prints to logger calls
  ([`3a5d7d0`](https://github.com/bec-project/bec_widgets/commit/3a5d7d07966ab9b38ba33bda0bed38c30f500c66))


## v0.104.0 (2024-09-04)

### Bug Fixes

- **scan_control**: Safeslot applied to run_scan to avoid faulty scan requests
  ([`9047916`](https://github.com/bec-project/bec_widgets/commit/90479167fb5cae393c884e71a80fcfdb48a76427))

- **scan_control**: Scan parameters can be loaded from the last executed scan from redis
  ([`ec3bc8b`](https://github.com/bec-project/bec_widgets/commit/ec3bc8b5194c680b847d3306c41eef4638ccfcc7))

- **toggle**: State can be determined with the widget initialisation
  ([`2cd9c7f`](https://github.com/bec-project/bec_widgets/commit/2cd9c7f5854f158468e53b5b29ec31b1ff1e00e6))

### Documentation

- **scan_control**: Docs extended
  ([`730e25f`](https://github.com/bec-project/bec_widgets/commit/730e25fd3a8be156603005982bfd2a2c2b16dff1))

### Features

- **scan_control**: Scan control remember the previously set parameters and shares kwarg settings
  across scans
  ([`d28f9b0`](https://github.com/bec-project/bec_widgets/commit/d28f9b04c45385179353cc247221ec821dcaa29b))

### Refactoring

- **scan_control**: Basic pydantic config added
  ([`fe8dc55`](https://github.com/bec-project/bec_widgets/commit/fe8dc55eb102c51c34bf9606690914da53b5ac02))

- **scan_control**: Scan control layout adjusted
  ([`85dcbda`](https://github.com/bec-project/bec_widgets/commit/85dcbdaa88fe77aeea7012bfc16f10c4f873f75e))

### Testing

- **conftest**: Only run cleanup checks if test passed
  ([`26920f8`](https://github.com/bec-project/bec_widgets/commit/26920f8482bdb35ece46df37232af50ab9cab463))

- **scan_control**: Tests extended for getting kwargs between scan switching and getting parameters
  from redis
  ([`b07e677`](https://github.com/bec-project/bec_widgets/commit/b07e67715c9284e9bf36056ba4ba8068f60cbaf3))


## v0.103.0 (2024-09-04)

### Bug Fixes

- **theme**: Fixed segfault for webengineview for auto updates
  ([`9866075`](https://github.com/bec-project/bec_widgets/commit/9866075100577948755b563dc7b7dc4cdc60d040))

### Continuous Integration

- Prefill variables for manual pipeline start
  ([`158c19e`](https://github.com/bec-project/bec_widgets/commit/158c19eda771562a325fd59405f9fd4cb9a17ed6))

### Features

- **vscode**: Open vscode on a free port
  ([`52da835`](https://github.com/bec-project/bec_widgets/commit/52da835803f2453096a8b7df23bee5fdf93ae2bb))

- **website**: Added method to wait until the webpage is loaded
  ([`9be19d4`](https://github.com/bec-project/bec_widgets/commit/9be19d4abebad08c5fc6bea936dd97475fe8f628))

### Testing

- **vscode**: Popen call does not have to be the only one
  ([`39f98ec`](https://github.com/bec-project/bec_widgets/commit/39f98ec223ba8b59e478ac788c08c59ffe886b4e))

- **webview**: Fixed tests after refactoring
  ([`d5eb30c`](https://github.com/bec-project/bec_widgets/commit/d5eb30cd7df4cb0dc3275dd362768afc211eaf2d))


## v0.102.0 (2024-09-04)

### Bug Fixes

- **queue_reset_button**: Queue reset has to be confirmed with msgBox
  ([`9dd43aa`](https://github.com/bec-project/bec_widgets/commit/9dd43aa1fd3991368002605df4389a7a7271011b))

### Documentation

- **buttons**: Buttons section of docs split to appearance and queue buttons
  ([`047aa26`](https://github.com/bec-project/bec_widgets/commit/047aa26a60220c826cc1375cf81daf11d1f3ab5c))

- **tests**: Added tests tutorial for widget
  ([`18d8561`](https://github.com/bec-project/bec_widgets/commit/18d8561c965d149a7662085f7dbe2a39a8c4a475))

### Features

- **queue**: Becqueue controls extended with Resume, Stop, Abort, Reset buttons
  ([`0d7c10e`](https://github.com/bec-project/bec_widgets/commit/0d7c10e670e4937787e1afaa19ca8259ac752486))

### Refactoring

- **tests**: Positioner box test changed to use create_widget fixture
  ([`df5eff3`](https://github.com/bec-project/bec_widgets/commit/df5eff3147c79ff0278e6a5a09c8f73d5236aed3))


## v0.101.0 (2024-09-02)

### Features

- Add Dap dialog widget
  ([`9781b77`](https://github.com/bec-project/bec_widgets/commit/9781b77de27b2810fbb1047a61b1832dd186db01))

### Refactoring

- Add docs, cleanup
  ([`61ecf49`](https://github.com/bec-project/bec_widgets/commit/61ecf491e52bfbfa0d5a84764a9095310659043d))


## v0.100.0 (2024-09-01)

### Bug Fixes

- **pyqt slot**: Removed slot decorator to avoid problems with pyqt6
  ([`6c1f89a`](https://github.com/bec-project/bec_widgets/commit/6c1f89ad39b7240ab1d1c1123422b99ae195bf01))

### Documentation

- **becwidget**: Improvements to the bec widget base class docs; fixed type hint import for sphinx
  ([`99d5e8e`](https://github.com/bec-project/bec_widgets/commit/99d5e8e71c7f89a53d7967126f4056dde005534c))

### Features

- **theme**: Added theme handler to bec widget base class; added tests
  ([`7fb938a`](https://github.com/bec-project/bec_widgets/commit/7fb938a8506685278ee5eeb6fe9a03f74b713cf8))


## v0.99.15 (2024-08-31)

### Bug Fixes

- **positioner_box**: Fixed positioner box dialog; added test; closes #332
  ([`0bf1cf9`](https://github.com/bec-project/bec_widgets/commit/0bf1cf9b8ab2f9171d5ff63d4e3672eb93e9a5fa))

- **theme**: Update pg axes on theme update
  ([`af23e74`](https://github.com/bec-project/bec_widgets/commit/af23e74f71152f4abc319ab7b45e65deefde3519))


## v0.99.14 (2024-08-30)

### Bug Fixes

- **color_button**: Inheritance changed to QWidget
  ([`3c0e501`](https://github.com/bec-project/bec_widgets/commit/3c0e501c56227d4d98ff0ac2186ff5065bff8d7a))

- **color_button**: Signal and slot added for selecting color and for emitting color after change
  ([`99a98de`](https://github.com/bec-project/bec_widgets/commit/99a98de8a3b7a83d71e4b567e865ac6f5c62a754))


## v0.99.13 (2024-08-30)

### Bug Fixes

- **dark mode button**: Fixed dark mode button state for external updates, including auto
  ([`a3110d9`](https://github.com/bec-project/bec_widgets/commit/a3110d98147295dcb1f9353f9aaf5461cba9232a))

### Documentation

- Minor updates to the widget tutorial
  ([`ec9c8f2`](https://github.com/bec-project/bec_widgets/commit/ec9c8f29633364c45ebd998a5411d428c1ce488d))

- **widget tutorial**: Step by step guide added
  ([`b32ced8`](https://github.com/bec-project/bec_widgets/commit/b32ced85fff628a9e1303a781630cdae3865238e))


## v0.99.12 (2024-08-29)

### Bug Fixes

- **abort_button**: Abort button added; some minor fixes
  ([`a568633`](https://github.com/bec-project/bec_widgets/commit/a568633c3206a8c26069d140f2d9a548bf4124b0))

- **reset_button**: Reset button added
  ([`6ed1efc`](https://github.com/bec-project/bec_widgets/commit/6ed1efc6af193908f70aa37fb73157d2ca6a62f4))

- **toolbar**: Widget action added
  ([`2efd487`](https://github.com/bec-project/bec_widgets/commit/2efd48736cbe04e84533f7933c552ea8274e2162))


## v0.99.11 (2024-08-29)

### Bug Fixes

- **resume_button**: Resume button added
  ([`8be8295`](https://github.com/bec-project/bec_widgets/commit/8be8295b2b38f36da210ab36c5da6d0a00e330cc))

### Refactoring

- Add option to select scan and hide arg bundle buttons
  ([`7dadab1`](https://github.com/bec-project/bec_widgets/commit/7dadab1f14aa41876ad39e8cdc7f7732248cc643))

- **icons**: General app icon changed; jupyter app icon changed to material icon
  ([`5d73fe4`](https://github.com/bec-project/bec_widgets/commit/5d73fe455a568ad40a9fadc5ce6e249d782ad20d))


## v0.99.10 (2024-08-29)

### Bug Fixes

- **stop_button**: Queue logic scan changed to halt instead of abort and reset
  ([`4a89028`](https://github.com/bec-project/bec_widgets/commit/4a890281f7eaef02d0ec9f4c5bf080be11fe0fe3))

### Refactoring

- Added hide option for device selection button
  ([`cdd1752`](https://github.com/bec-project/bec_widgets/commit/cdd175207e922904b2efbb2d9ecf7c556c617f2e))

- **stop_button**: Stop button changed to QWidget and adapted for toolbar
  ([`097946f`](https://github.com/bec-project/bec_widgets/commit/097946fd688b8faf770e7cc0e689ea668206bc7a))


## v0.99.9 (2024-08-28)

### Bug Fixes

- Fixed build process and excluded docs and tests from tarballs and wheels
  ([`719254c`](https://github.com/bec-project/bec_widgets/commit/719254cf0a48e1fc4bd541edba239570778bcfea))


## v0.99.8 (2024-08-28)

### Bug Fixes

- **website**: Fixed designer integration for website widget
  ([`5f37e86`](https://github.com/bec-project/bec_widgets/commit/5f37e862c95ac7173b6918ad39bcaef938dad698))

### Refactoring

- **website**: Changed inheritance of website widget to simple qwidget; closes #325
  ([`9925bbd`](https://github.com/bec-project/bec_widgets/commit/9925bbdb48b55eacbbce9fd6a1555a21b84221f9))


## v0.99.7 (2024-08-28)

### Bug Fixes

- **toolbar**: Material icons can accept color as kwarg
  ([`ffc871e`](https://github.com/bec-project/bec_widgets/commit/ffc871ebbd3b68abc3e151bb8f5849e6c50e775e))


## v0.99.6 (2024-08-28)

### Bug Fixes

- **toolbar**: Use of native qt separators
  ([`09c6c93`](https://github.com/bec-project/bec_widgets/commit/09c6c93c397ce4a21c293f6c79106c74b2db65ca))

### Documentation

- Various bugs fixed
  ([`c31e9a3`](https://github.com/bec-project/bec_widgets/commit/c31e9a3aff3ee8e984674dee0965ee7f1b6e2b8f))


## v0.99.5 (2024-08-28)

### Bug Fixes

- **dock_area**: Dark button added
  ([`e6f204b`](https://github.com/bec-project/bec_widgets/commit/e6f204b6aa295747a68769f43af2e549149b401a))

### Documentation

- **index**: Index page is centered
  ([`02239de`](https://github.com/bec-project/bec_widgets/commit/02239de0a36fcd6cbf97990b0dec1ddf7ecf6ba6))


## v0.99.4 (2024-08-28)

### Bug Fixes

- **theme**: Apply theme to all pyqtgraph widgets on manual updates
  ([`c550186`](https://github.com/bec-project/bec_widgets/commit/c5501860e8e07a53f4bce144d44ed39eda6290ef))

### Documentation

- **buttons**: Added missing buttons docs
  ([`4e5520a`](https://github.com/bec-project/bec_widgets/commit/4e5520aee2115d2fc0cebb3865433478a5ec8253))

- **developer**: Tutorial for BECWidget base class
  ([`ac2cb51`](https://github.com/bec-project/bec_widgets/commit/ac2cb5197deef4d51e26ee5beb070eba3ffc210d))

### Refactoring

- **buttons**: Changed grid and thumbnail fig in gallery
  ([`4591ba8`](https://github.com/bec-project/bec_widgets/commit/4591ba8f73e22aba7258cad93c073f1387cb74a0))

- **icons**: Moved widget icons to class attribute ICON_NAME
  ([`e890091`](https://github.com/bec-project/bec_widgets/commit/e890091d862e42317c7a54fc414ba37c85f268b0))

- **icons**: Removed toolbar icons from assets
  ([`f335763`](https://github.com/bec-project/bec_widgets/commit/f335763280adb1d83ba31f073ce206e4cb5d15ef))


## v0.99.3 (2024-08-27)

### Bug Fixes

- **cmaps**: Unified all defaults to magma cmap
  ([`1ca9499`](https://github.com/bec-project/bec_widgets/commit/1ca9499edd334c19fe1e7aac71d3940a80a1ec95))

- **color maps**: Color maps should take the background color into account; fixed min colors to 10
  ([`060935f`](https://github.com/bec-project/bec_widgets/commit/060935ffc5472a958c337bf60834c5291f104ece))

### Build System

- Updated min version of bec qthemes
  ([`d482434`](https://github.com/bec-project/bec_widgets/commit/d48243483ef8228cc5eb85e40a6b8f5da3b45520))


## v0.99.2 (2024-08-27)

### Bug Fixes

- **widgets**: Fixed default theme for widgets
  ([`cf28730`](https://github.com/bec-project/bec_widgets/commit/cf28730515e3c2d5914e0205768734c578711e5c))

If not theme is set, the init of the BECWidget base class sets the default theme to "dark"

### Continuous Integration

- Additional tests are not allowed to fail
  ([`bb385f0`](https://github.com/bec-project/bec_widgets/commit/bb385f07ca18904461a541b5cadde05398c84438))


## v0.99.1 (2024-08-27)

### Bug Fixes

- **crosshair**: Emit all crosshair events, not just line coordinates
  ([`2265458`](https://github.com/bec-project/bec_widgets/commit/2265458dcc57970db18c62619f5877d542d72e81))


## v0.99.0 (2024-08-25)

### Bug Fixes

- **toggle**: Emit state change
  ([`c4f3308`](https://github.com/bec-project/bec_widgets/commit/c4f3308dc0c3e4b2064760ccd7372d71b3e49f96))

### Documentation

- **darkmodebutton**: Added dark mode button docs
  ([`406c263`](https://github.com/bec-project/bec_widgets/commit/406c263746f0e809c1a4d98356c48f40428c23d7))

### Features

- **darkmodebutton**: Added button to toggle between dark and light mode
  ([`cc8c166`](https://github.com/bec-project/bec_widgets/commit/cc8c166b5c1d37e0f64c83801b2347a54a6550b6))

### Refactoring

- **darkmodebutton**: Renamed set_dark_mode_enabled to toggle_dark_mode
  ([`c70724a`](https://github.com/bec-project/bec_widgets/commit/c70724a456900bcb06b040407a2c5d497e49ce77))

### Testing

- **dark_mode_button**: Added tests for dark mode button
  ([`df35aab`](https://github.com/bec-project/bec_widgets/commit/df35aabff30c5d00b1c441132bd370446653741e))


## v0.98.0 (2024-08-25)

### Bug Fixes

- Fix color palette if qtheme was not called
  ([`3f3b207`](https://github.com/bec-project/bec_widgets/commit/3f3b207295ebd406ebaeecee465c774965161b8b))

- Transitioning to material icons
  ([`2a82032`](https://github.com/bec-project/bec_widgets/commit/2a82032644a84e38df04e2035a6aa63f4a046360))

- Use globally set theme instead of the internal bec widgets theme
  ([`77c5aa7`](https://github.com/bec-project/bec_widgets/commit/77c5aa741cf1f5b969a42aa878aa2965176dbf41))

- **dock_area**: Transitioned to MaterialIconAction
  ([`88a2f66`](https://github.com/bec-project/bec_widgets/commit/88a2f667588e9aeb34ae556fa327898824052bc3))

- **figure**: Removed theme from figure init
  ([`e42b84c`](https://github.com/bec-project/bec_widgets/commit/e42b84c63650297d67feffccc02a2c2ba111ca79))

- **toolbar**: Removed hardcoded color values
  ([`afdf4e8`](https://github.com/bec-project/bec_widgets/commit/afdf4e8782a22566932180224fa1c924d24c810f))

- **waveform**: Fixed icon appearance
  ([`36ad464`](https://github.com/bec-project/bec_widgets/commit/36ad4641594b67c9b789515c28f7db78a12757ee))

### Features

- **themes**: Added set_theme method
  ([`2b4449a`](https://github.com/bec-project/bec_widgets/commit/2b4449afebdda0a97f95712a1353cf40ec55c283))

### Refactoring

- **waveform**: Use set theme for demo
  ([`44cfda1`](https://github.com/bec-project/bec_widgets/commit/44cfda1c07306669c9a4e09706d95e6b91dee370))


## v0.97.0 (2024-08-23)

### Bug Fixes

- **toolbar icon**: Fixed material icon toolbar for theme changes
  ([`3ecbd60`](https://github.com/bec-project/bec_widgets/commit/3ecbd60627994417c9175364e5909710dbcdceb2))

### Features

- **designer**: Added designer icon factory
  ([`82a55dd`](https://github.com/bec-project/bec_widgets/commit/82a55ddf3eafb589cb63408db1c0e7e5c9d629da))


## v0.96.3 (2024-08-23)

### Bug Fixes

- Minor fixes for type annotations
  ([`8c2e7c8`](https://github.com/bec-project/bec_widgets/commit/8c2e7c82592ace50e4e1f47e392a0ddc988f57ae))

### Documentation

- **dispatcher**: Docs added
  ([`dd7c71b`](https://github.com/bec-project/bec_widgets/commit/dd7c71bb1e0b7ef5398b1e1a05fc1147c772420a))


## v0.96.2 (2024-08-22)

### Bug Fixes

- **waveform**: Skip validation for curves that are not BECCurve instances
  ([`617db36`](https://github.com/bec-project/bec_widgets/commit/617db36ed4932c8a0633724079b695bc67d5c77b))

- **waveform**: Validation of custom curves removed
  ([`af28574`](https://github.com/bec-project/bec_widgets/commit/af28574bd58457a05f1269f121db01ad627b5769))


## v0.96.1 (2024-08-22)

### Bug Fixes

- Bubble-up signals
  ([`2fe72c9`](https://github.com/bec-project/bec_widgets/commit/2fe72c9ccb71bcb196a1b78197b73acf9aa3f506))

- **crosshair**: Fixed crosshair for image and waveforms
  ([`37835cb`](https://github.com/bec-project/bec_widgets/commit/37835cbf76ca3ba1081f514ee7793244ac500e7f))

- **crosshair**: Update markers if necessary
  ([`4473805`](https://github.com/bec-project/bec_widgets/commit/44738057a36f5de2bbb55affdd309f92286d4a0f))

- **waveform_widget**: Fixed icon appearance
  ([`f98a9f9`](https://github.com/bec-project/bec_widgets/commit/f98a9f9771b93226d47830aa52f45739624f51b4))

### Continuous Integration

- Fail pytest after 2 failed tests
  ([`f0203d9`](https://github.com/bec-project/bec_widgets/commit/f0203d9bf60c4975ba5ab93a057d9091762454d5))


## v0.96.0 (2024-08-22)

### Documentation

- **scan_control**: Added designer options
  ([`9d7718c`](https://github.com/bec-project/bec_widgets/commit/9d7718c3d9badf14150174410b9958a3134a1e23))

### Features

- **scan_control**: Added the ability to configure the scan control widget from designer
  ([`9d8fb0b`](https://github.com/bec-project/bec_widgets/commit/9d8fb0b761efa92972399bcd9aea28e956074380))


## v0.95.1 (2024-08-22)

### Bug Fixes

- **docs**: Changed link to scan gui config in main docs
  ([`640464a`](https://github.com/bec-project/bec_widgets/commit/640464a6543b2111bdb58d0174f2ce86c5836cbe))

### Documentation

- Links section added
  ([`2bf5c70`](https://github.com/bec-project/bec_widgets/commit/2bf5c7096e7d822713e1b50bde89f072e6356e17))

### Refactoring

- Moved to dynamically loaded material design icons
  ([`1d2afaa`](https://github.com/bec-project/bec_widgets/commit/1d2afaa09e64b7f714d72796e87e2cb49b2a75a7))

- Removed designer pngs
  ([`84abe46`](https://github.com/bec-project/bec_widgets/commit/84abe460502d838aac41bb8ff63d93c9fcec9214))


## v0.95.0 (2024-08-21)

### Bug Fixes

- **device_browser**: Fixed plugin assignment for designer
  ([`6500393`](https://github.com/bec-project/bec_widgets/commit/650039303aae9bbec62c676285938416fff146ce))

### Documentation

- Added sphinx-inline-tabs as sphinx dependency
  ([`e9ecd26`](https://github.com/bec-project/bec_widgets/commit/e9ecd268c602ea9572df0e8d508e49ee62d0c170))

- **cards**: Changed index cards to custom css class instead of overwriting the default sd-card
  theme
  ([`91ba30e`](https://github.com/bec-project/bec_widgets/commit/91ba30e8d054a9c7f6c6d98b21113a5d0b1bbbbb))

- **device_browser**: Added user docs
  ([`2c31cc9`](https://github.com/bec-project/bec_widgets/commit/2c31cc90ae751f14a653cbbdd6c353d6359aaafe))

- **user**: Widget gallery with documentation added
  ([`7357f3d`](https://github.com/bec-project/bec_widgets/commit/7357f3d2a189f9f04954a027f39ce07c394d57ec))

### Features

- **cli**: Added device_browser to cli
  ([`196504b`](https://github.com/bec-project/bec_widgets/commit/196504b533367a899c19b88af4ccd5b39dc46aac))

- **widgets**: Added device_browser widget
  ([`73f5a2f`](https://github.com/bec-project/bec_widgets/commit/73f5a2f085b289ac18fa8a918b6ad7cfed595fb4))

### Refactoring

- **docs**: Review response
  ([`4790afd`](https://github.com/bec-project/bec_widgets/commit/4790afde3d61fc9beb073c2775c339d4f80779e3))

### Testing

- Added test for device browser
  ([`e870e5b`](https://github.com/bec-project/bec_widgets/commit/e870e5ba083c61df581c9c0305adabe72967f997))


## v0.94.7 (2024-08-20)

### Bug Fixes

- Formatting of stdout, stderr captured text for logger
  ([`939f834`](https://github.com/bec-project/bec_widgets/commit/939f834a26ddbac0bdead0b60b1cdf52014f182f))


## v0.94.6 (2024-08-14)

### Bug Fixes

- **server**: Emit heartbeat with state
  ([`bc2abe9`](https://github.com/bec-project/bec_widgets/commit/bc2abe945fb5adeec89ed5ac45e966db86ce6ffc))


## v0.94.5 (2024-08-14)

### Bug Fixes

- Removed qcoreapplication for polling events
  ([`4d02b42`](https://github.com/bec-project/bec_widgets/commit/4d02b42f11e9882b843317255a4975565c8a536f))

- **rpc**: Use client singleton instead of dispatcher
  ([`ea9240d`](https://github.com/bec-project/bec_widgets/commit/ea9240d2f71931082f33fb6b68231469875c3d63))

### Build System

- Increased min version of bec to 2.21.4
  ([`4f96d0e`](https://github.com/bec-project/bec_widgets/commit/4f96d0e4a14edc4b2839c1dddeda384737dc7a8a))

Since we now rely on reusing the BECClient singleton, we need the fix introduced with 2.21.4 in BEC.


## v0.94.4 (2024-08-14)

### Bug Fixes

- Do not shutdown client in "close"
  ([`198c1d1`](https://github.com/bec-project/bec_widgets/commit/198c1d1064cc2dae55de4b941929341faddacb28))

Terminating client connections has to be done at the application level

### Documentation

- Review developer section; add introduction
  ([`2af5c94`](https://github.com/bec-project/bec_widgets/commit/2af5c94913a3435c1839034df4f45f885b56d08b))


## v0.94.3 (2024-08-13)

### Bug Fixes

- **curve_dialog**: Async curves are shown in curve dialog after addition.
  ([`7aeb2b5`](https://github.com/bec-project/bec_widgets/commit/7aeb2b5c26c7c2851e8d663d32521da8daec95ef))

- **waveform**: Async device entry is correctly passed, updated and with new scan the previous data
  are cleared
  ([`d56ea95`](https://github.com/bec-project/bec_widgets/commit/d56ea95ef97bfdd0bc3eeddc4505d20b38e28559))

### Testing

- **waveform_widget**: Added tests for axis setting and curve dialog
  ([`f285b35`](https://github.com/bec-project/bec_widgets/commit/f285b35b491660549e74349318119f7c2c44f619))


## v0.94.2 (2024-08-13)

### Bug Fixes

- **image**: Image is single image mode do not raise popup error when connected twice with the same
  monitor
  ([`98b79aa`](https://github.com/bec-project/bec_widgets/commit/98b79aac7b47b73137f4d582f7f1d552b1d95366))


## v0.94.1 (2024-08-12)

### Bug Fixes

- Issue #292, wrong key was used to clean _slots internal dictionary
  ([`93d3977`](https://github.com/bec-project/bec_widgets/commit/93d397759c756397604ebff5e24f3a580be8620d))


## v0.94.0 (2024-08-08)

### Features

- Add PositionerControlLine
  ([`c80a7cd`](https://github.com/bec-project/bec_widgets/commit/c80a7cd1083baa9543a2cee2e3c3a51dfd209b19))

### Refactoring

- Adjust dimensions
  ([`0273bf4`](https://github.com/bec-project/bec_widgets/commit/0273bf485694609325b5b556a3c69fb53c18446e))


## v0.93.5 (2024-08-08)

### Bug Fixes

- **positioner_box**: Icons fixed
  ([`281633d`](https://github.com/bec-project/bec_widgets/commit/281633deff15b6879dac3a4f0770fa6949aaecdc))

### Refactoring

- Add button for positioner selection
  ([`0d190c5`](https://github.com/bec-project/bec_widgets/commit/0d190c5c5996e59fec4bdd44d2003e10e200b009))

### Testing

- **auto-update**: Wait for rendering
  ([`6d2442d`](https://github.com/bec-project/bec_widgets/commit/6d2442d23c683fe92af13df982ce681c07e99cde))

- **dap**: Wait for fit
  ([`6269009`](https://github.com/bec-project/bec_widgets/commit/6269009e5451f830cdee58a514c7858483488a8d))


## v0.93.4 (2024-08-07)

### Bug Fixes

- Add validation for bec_lib.device.Positioner; closes #268
  ([`eb54e9f`](https://github.com/bec-project/bec_widgets/commit/eb54e9f788e97af23db8fe0c78f8facb8688bb99))

- Rename DeviceBox to PositionerBox, fix test for validation
  ([`37aa371`](https://github.com/bec-project/bec_widgets/commit/37aa371e7c4c62d70abf37abc125db0c088790fe))


## v0.93.3 (2024-08-07)

### Bug Fixes

- **dock**: Properly shut down docks and dock areas
  ([`bc26497`](https://github.com/bec-project/bec_widgets/commit/bc264975b1363c9dfea516621d7878c320677d15))

- **dock**: Properly shut down docks and temp areas
  ([`99ee545`](https://github.com/bec-project/bec_widgets/commit/99ee545e41c6078654958b668b5b329f85553d16))

- **figure**: Cleanup pyqtgraph
  ([`ad07bbf`](https://github.com/bec-project/bec_widgets/commit/ad07bbf85e9c8d9838bdd686f69d41c235b7db19))

- **settings**: Shut down settings dialog
  ([`b50b3a2`](https://github.com/bec-project/bec_widgets/commit/b50b3a27e68956e10e8169a0aa698c911d2d9642))

- **website**: Fixed teardown of website widgets
  ([`a3d4f5a`](https://github.com/bec-project/bec_widgets/commit/a3d4f5ac4bc52acfed2791a1724fade6972ed320))

### Testing

- Ensure all toplevelwidgets are closed
  ([`f9e5897`](https://github.com/bec-project/bec_widgets/commit/f9e58979009cf632feea529700ad191401dd7eb8))

- Removed explicit call to close the widget
  ([`bf6294e`](https://github.com/bec-project/bec_widgets/commit/bf6294ecbfd494565d2dc215e4d7e0c280ac7745))

- Removed quit from teardown
  ([`cf94599`](https://github.com/bec-project/bec_widgets/commit/cf94599c2544d6831c8afbe7b340082077557ed1))

- Use factory instead of fixture to properly cleanup widgets on teardown
  ([`9856857`](https://github.com/bec-project/bec_widgets/commit/9856857f4cc7fa229c10d00fbae4452464a207cb))


## v0.93.2 (2024-08-07)

### Bug Fixes

- **scan_group_box**: Scan Spinboxes limits increased to max allowed values; setting dialog for step
  size and decimal precision for ScanDoubleSpinBox on right click
  ([`a372925`](https://github.com/bec-project/bec_widgets/commit/a372925fffa787c686198ae7cb3f9c15b459c109))


## v0.93.1 (2024-08-06)

### Bug Fixes

- **dock**: Docks have more recognizable red icon for closing docks
  ([`af86860`](https://github.com/bec-project/bec_widgets/commit/af86860bf35474805fb1a7bc3725cf8835ed4cc7))

### Documentation

- Added video tutorial section with BSEG YT video
  ([`302ae90`](https://github.com/bec-project/bec_widgets/commit/302ae90139f6a88e2401fe29fe312387486e27a9))


## v0.93.0 (2024-08-05)

### Features

- **themes**: Moved themes to bec_qthemes
  ([`5aad401`](https://github.com/bec-project/bec_widgets/commit/5aad401ef8774c7330784f72cd3b9d8c253e2b6a))

This reverts commit fd6ae91993a23a7b8dbb2cf3c4b7c3eda6d2b0f6


## v0.92.5 (2024-08-05)

### Bug Fixes

- **spinner**: Stop timer on close event
  ([`30fef92`](https://github.com/bec-project/bec_widgets/commit/30fef929cf6fb4b73f48151c92a0ee54c734031d))

- **status_box**: Fix cleanup of status box
  ([`1f30dd7`](https://github.com/bec-project/bec_widgets/commit/1f30dd73a9c1e3135087a5eef92c7329f54a604e))

### Refactoring

- **queue**: Refactored bec queue to inherit only from qwidget
  ([`7616ca0`](https://github.com/bec-project/bec_widgets/commit/7616ca0e145e233ccb48029a8c0b54b54b5b4194))

### Testing

- Register all widgets with qtbot and close them
  ([`73cd11e`](https://github.com/bec-project/bec_widgets/commit/73cd11e47277e4437554b785a9551b28a572094f))


## v0.92.4 (2024-07-31)

### Bug Fixes

- Fix missmatch of signal/slot in image and motormap
  ([`dcc5fd7`](https://github.com/bec-project/bec_widgets/commit/dcc5fd71ee9f51767a7b2b1ed6200e89d1ef754c))


## v0.92.3 (2024-07-28)

### Bug Fixes

- **docs**: Moved to pyside6
  ([`71873dd`](https://github.com/bec-project/bec_widgets/commit/71873ddf359516ded8f74f4d2f73df4156aa1368))


## v0.92.2 (2024-07-28)

### Bug Fixes

- **widgets**: Fixed import for tictactoe example
  ([`995a795`](https://github.com/bec-project/bec_widgets/commit/995a795060bebe25c17108d80ae0fa30463f03b1))


## v0.92.1 (2024-07-28)

### Bug Fixes

- Add xvfb to draw offscreen
  ([`3d681f7`](https://github.com/bec-project/bec_widgets/commit/3d681f77e144e74138fc5fa65630004d7c166878))

- Always add a QApplication for tests
  ([`61a4e32`](https://github.com/bec-project/bec_widgets/commit/61a4e32deb337ed27f2f43358b88b7266413b58e))

- Linting
  ([`a3fe205`](https://github.com/bec-project/bec_widgets/commit/a3fe20500ae2ac03dcde07432f7e21ce5262ce46))

- Metaclass + QObject segfaults PyQt(cpp bindings)
  ([`fc57b7a`](https://github.com/bec-project/bec_widgets/commit/fc57b7a1262031a2df9e6a99493db87e766b779a))

- Reset ErrorPopup singleton between tests
  ([`5a9ccfd`](https://github.com/bec-project/bec_widgets/commit/5a9ccfd1f6d2aacd5d86c1a34f74163b272d1ae4))

- Use SafeSlot instead of Slot
  ([`bc1e239`](https://github.com/bec-project/bec_widgets/commit/bc1e23944cc0e5a861e3d0b4dc5b4ac6292d5269))

### Build System

- **ci**: Install ophyd_devices in editable mode for pipelines
  ([`06205e0`](https://github.com/bec-project/bec_widgets/commit/06205e07903d93accf40abab153f440059f236ed))

### Refactoring

- Rename device_monitor to device_monitor_2d
  ([`714e1e1`](https://github.com/bec-project/bec_widgets/commit/714e1e139e0033d2725fefb636c419ca137a68c6))

- Renamed DeviceMonitor2DMessage
  ([`4be6fd6`](https://github.com/bec-project/bec_widgets/commit/4be6fd6b83ea1048f16310f7d2bbe777b13b245e))


## v0.92.0 (2024-07-24)

### Bug Fixes

- **device_combobox**: Set minimum size to 125px
  ([`1206e15`](https://github.com/bec-project/bec_widgets/commit/1206e153094cd8505badf69a1461572a76b4c5ad))

- **dock**: Custom label can be created closable
  ([`4457ef2`](https://github.com/bec-project/bec_widgets/commit/4457ef2147e21b856c9dcaf63c81ba98002dcaf1))

### Features

- **dock**: Dock style sheets updated
  ([`8ca60d5`](https://github.com/bec-project/bec_widgets/commit/8ca60d54b3cfa621172ce097fc1ba514c47ebac7))

- **general_gui**: General gui added
  ([`5696c99`](https://github.com/bec-project/bec_widgets/commit/5696c993dc1c0da40ff3e99f754c246cc017ea32))


## v0.91.0 (2024-07-23)

### Bug Fixes

- **plugins**: Qt Designer plugins icons adjusted
  ([`f4844d2`](https://github.com/bec-project/bec_widgets/commit/f4844d2e067ce75dc64b89b230d7932b308ddfc2))

- **status_item**: Icons changed to material design
  ([`1b9c55a`](https://github.com/bec-project/bec_widgets/commit/1b9c55a46a0dfd8678c8e95ff64dd6e8cfb9233e))

### Features

- **dock_area**: Added toolbar to dock area to add widgets without CLI interactions
  ([`cce1367`](https://github.com/bec-project/bec_widgets/commit/cce1367a72fca7206d351894bd1831b7bbfa7ec6))

- **dock_area**: Plugin added
  ([`a16b87a`](https://github.com/bec-project/bec_widgets/commit/a16b87ac28d164230dd2e8020f50ff3a63cd407e))

- **toolbar**: Expandable menu actions
  ([`28f26e9`](https://github.com/bec-project/bec_widgets/commit/28f26e92a46063db1a194be552156a5d3b2c43e7))

### Testing

- **dock_area**: Tests extended
  ([`06fab0e`](https://github.com/bec-project/bec_widgets/commit/06fab0eab926cef5677d4988fd1fce09da342dd8))


## v0.90.0 (2024-07-23)

### Bug Fixes

- **axis_setting**: Fix compatibility for issue with horizontal line for PyQt6
  ([`1cf6e32`](https://github.com/bec-project/bec_widgets/commit/1cf6e32303f82bc7c3f3391d0e96a88bc31f29fc))

- **image**: Only single monitor image is allowed
  ([`fe7e542`](https://github.com/bec-project/bec_widgets/commit/fe7e542b19dc5b401523501acb74ac03edf62ad4))

- **image**: Raw data are saved in image item to always have precise processing
  ([`c15035b`](https://github.com/bec-project/bec_widgets/commit/c15035b6b769a96780a16da9e7f75af3b823654c))

- **image_widget**: Image widget adjusted
  ([`3d2ca48`](https://github.com/bec-project/bec_widgets/commit/3d2ca4855c36fe0af59a4b540caa3c8023a81773))

- **image_widget**: Image_widget autorange fixed
  ([`7f49893`](https://github.com/bec-project/bec_widgets/commit/7f49893d2ce3b9d02efa764f7f10442ed6ab8f3c))

### Features

- **image_widget**: All toolbar actions added
  ([`501eb92`](https://github.com/bec-project/bec_widgets/commit/501eb923f12fa6aaa93f5428ca78e57694edfbc0))

- **image_widget**: Image_widget added
  ([`6a9317f`](https://github.com/bec-project/bec_widgets/commit/6a9317facda896ee784c7fc1db0cd3d68cdfcf73))

- **image_widget**: Plugin added
  ([`4371168`](https://github.com/bec-project/bec_widgets/commit/43711680ba253f81fb0ffe764bcaae701b02bb49))

### Refactoring

- **jupyter_console_example**: Added examples of standalone widgets
  ([`ba0d1ea`](https://github.com/bec-project/bec_widgets/commit/ba0d1ea9031b4ae2e2e73bf269fbfad973b924a5))

### Testing

- **image_widget**: Tests added
  ([`70fb276`](https://github.com/bec-project/bec_widgets/commit/70fb276fdf31dffc105435d3dfe7c5caea0b10ce))


## v0.89.0 (2024-07-22)

### Features

- **themes**: Moved themes to bec_qthemes
  ([`3798714`](https://github.com/bec-project/bec_widgets/commit/3798714369adf4023f833b7749d2f46a0ec74eee))


## v0.88.1 (2024-07-22)

### Bug Fixes

- **plot_base**: Set_xy autorange moved to plotbase from waveform
  ([`a3dff7d`](https://github.com/bec-project/bec_widgets/commit/a3dff7decc16115c12dc6b4ef1572552368da309))

### Documentation

- Readthedocs icon path fixed
  ([`2bcaa42`](https://github.com/bec-project/bec_widgets/commit/2bcaa4256d6daaefacb3ead8c72458d7b1498e29))

### Refactoring

- **toolbar**: Generalizations of the ToolBarAction
  ([`ad112d1`](https://github.com/bec-project/bec_widgets/commit/ad112d1f08157f6987edd48a0bacf9f669ef1997))


## v0.88.0 (2024-07-19)

### Bug Fixes

- **colormap_selector**: Compatibility for PyQt6 when using designer fixed
  ([`50135b5`](https://github.com/bec-project/bec_widgets/commit/50135b5fe90a88618291e9357f180cb19251dace))

- **waveform**: Colormaps of curves can be changed and normalised
  ([`33495cf`](https://github.com/bec-project/bec_widgets/commit/33495cfe03b363f18db61d8af2983f49027b7a43))

feat(waveform): colormap can be changed from curve dialog

fix(curve_dialog): default dialog parameters fixed

curve Dialog colormap WIP

- **waveform_widget**: Adapted for BECWidget base class
  ([`6eb313f`](https://github.com/bec-project/bec_widgets/commit/6eb313fa76e559d62ecd8fa8849142b83817e47c))

- **waveform_widget**: Adapted for changes from improved scan logic from waveform widget
  ([`8ac35d7`](https://github.com/bec-project/bec_widgets/commit/8ac35d7280b1ff007c10612228d163cc0c5d1a99))

- **waveform_widget**: Plot API unified with BECFigure
  ([`2c8764a`](https://github.com/bec-project/bec_widgets/commit/2c8764a27de89b39b717032b58465e120ec57fbc))

- **waveform_widget**: Temporary disabled save/load config
  ([`7089cf3`](https://github.com/bec-project/bec_widgets/commit/7089cf356a43d805241d5621952e544d690e65e0))

- **waveform_widget**: Use @SafeSlot decorator for automatic error message
  ([`8e588d7`](https://github.com/bec-project/bec_widgets/commit/8e588d79c86e950f6915e89c08fa9415c4bd8033))

### Features

- **curve_dialog**: Add DAP functionality
  ([`e830565`](https://github.com/bec-project/bec_widgets/commit/e8305652fde384da037242cf8f7e3606f22bcfb6))

- **curve_dialog**: Curves can be added
  ([`c926a75`](https://github.com/bec-project/bec_widgets/commit/c926a75a7927d672c044ea8f68771209ae5accc6))

- **figure**: Export dialog can be launched from CLI and from toolbar
  ([`6ff6111`](https://github.com/bec-project/bec_widgets/commit/6ff611109153b9412dce37c527b19e839d99bba7))

- **waveform**: Export to matplotlib window of current scene
  ([`8d93405`](https://github.com/bec-project/bec_widgets/commit/8d9340539967b06b1e15f21a2106a39d5c740f31))

- **waveform_widget**: Added error handle utility
  ([`a8ff1d4`](https://github.com/bec-project/bec_widgets/commit/a8ff1d4cd09cae5eaeb4bd0ea90fdd102e32f3a3))

- **waveform_widget**: Autorange button
  ([`8df6b00`](https://github.com/bec-project/bec_widgets/commit/8df6b003e5c6a942fa2e875d9790e492c087bf26))

- **waveform_widget**: Becwaveformwidget added with toolbar
  ([`755b394`](https://github.com/bec-project/bec_widgets/commit/755b394c1c4d7c443c442d89c630d08ce5415554))

- **waveform_widget**: Becwaveformwidget toolbar added import/export config
  ([`fa9b171`](https://github.com/bec-project/bec_widgets/commit/fa9b17191ddbb4043a658dae9aa0801e1dc22b84))

- **waveform_widget**: Dap parameter window
  ([`1e551d6`](https://github.com/bec-project/bec_widgets/commit/1e551d6e9696f79ea2e0a179d13a4fc6c2a128b2))

- **waveform_widget**: Designer plugin added
  ([`1f8ef52`](https://github.com/bec-project/bec_widgets/commit/1f8ef52b606283038052640849094f515a463403))

- **waveform_widget**: Switch between drag and rectangle mode
  ([`2be009c`](https://github.com/bec-project/bec_widgets/commit/2be009c6477ba26c5cfb4d827534c5d5eb428999))

### Refactoring

- **icons**: Icons moved to the assets directory
  ([`a8b6ef2`](https://github.com/bec-project/bec_widgets/commit/a8b6ef20cccae87515b10f054d0ed5b10e152769))

- **waveform_widget**: Removed PYSIDE6 check
  ([`47fcb9e`](https://github.com/bec-project/bec_widgets/commit/47fcb9ebfe35ae600cced95a1edc68f6f6e37a04))

### Testing

- **waveform_widget**: Test added
  ([`8d764e2`](https://github.com/bec-project/bec_widgets/commit/8d764e2d46a1e017dadc3c4630648c1ca708afc2))


## v0.87.1 (2024-07-18)

### Bug Fixes

- Add exit handlers for BECConnection objects
  ([`6202d22`](https://github.com/bec-project/bec_widgets/commit/6202d224fe85c103a4c33bd8c255f18cfd027303))

- Add missing close() call, ensure jupyter console client.shutdown() is called in closeEvent
  ([`e52ee26`](https://github.com/bec-project/bec_widgets/commit/e52ee2604cb35096f1bd833ca9516d8a34197d35))

- Becwidget checks if it is a widget, and implements closeEvent and cleanup
  ([`d64758f`](https://github.com/bec-project/bec_widgets/commit/d64758f268cad69e6a17bd52dc9913a6367d3cde))

- **dock**: Added hasattr to cleanup method for widgets
  ([`d75c55b`](https://github.com/bec-project/bec_widgets/commit/d75c55b2b1ccf156fb789c7813f1c5bdf256f860))

### Refactoring

- Becwidget is a mixin based on BECConnector, for each QWidget in BEC
  ([`c7feb69`](https://github.com/bec-project/bec_widgets/commit/c7feb6952d590b569f7b0cba3b019a9af0ce0c93))

Handles closeEvent() and RPC registering/unregistering


## v0.87.0 (2024-07-17)

### Features

- **qt_utils**: Added error handle utility with popup messageBoxes
  ([`196ef7a`](https://github.com/bec-project/bec_widgets/commit/196ef7afe11a1b5dcc536f8859dc3b6044ea628e))

- **qt_utils**: Added warning utility with simple API to setup warning message
  ([`787f749`](https://github.com/bec-project/bec_widgets/commit/787f74949bac27aaa51cbb43911919071481707c))


## v0.86.0 (2024-07-17)

### Features

- **toolbar**: Added separator action
  ([`ba69e79`](https://github.com/bec-project/bec_widgets/commit/ba69e7957cd20df1557ac0c3a9ca43a54493c34d))


## v0.85.1 (2024-07-17)

### Bug Fixes

- **waveform**: Readout_priority dict fixed, not overwritten to 'baseline' key
  ([`b5b0aa4`](https://github.com/bec-project/bec_widgets/commit/b5b0aa4f82a998bb0162dc319591e854204a7354))


## v0.85.0 (2024-07-16)

### Features

- **color_map_selector**: Added colormap selector with plugin
  ([`b98fd00`](https://github.com/bec-project/bec_widgets/commit/b98fd00adef97adf57f49b60ade99972b9f5a6bc))


## v0.84.0 (2024-07-15)

### Bug Fixes

- **bec_dispatcher**: Connect_slot can accept kwargs
  ([`0aa317a`](https://github.com/bec-project/bec_widgets/commit/0aa317aae58d3612d46f05b85f8b0db3d12bbe14))

- **waveform**: Dap leaked RID for all daps in current process; dap RID is now f"{scan_id}-{gui_id}"
  to distinguish for each plot instance
  ([`d23fd8b`](https://github.com/bec-project/bec_widgets/commit/d23fd8bd074ede6e14eb8e85e025cbced4bd45ef))

- **waveform**: Data for axis are taken by separate method; validation consolidated
  ([`fc5a8bd`](https://github.com/bec-project/bec_widgets/commit/fc5a8bdd8b260f5e9b59ec71a4610c57442e43fe))

- **waveform**: Only one type of x axis allowed; x mode validated
  ([`9d6ae87`](https://github.com/bec-project/bec_widgets/commit/9d6ae87d0f03ca227570fcca8af2d8190828d271))

- **waveform**: Set_x method various bugs fixed
  ([`8516a1d`](https://github.com/bec-project/bec_widgets/commit/8516a1d639925a877f174fa13f427a71131cc918))

- **waveform**: Timestamp are not converted to human readable format
  ([`e495fd3`](https://github.com/bec-project/bec_widgets/commit/e495fd30c4c16474689943c7263e3060cb09ffb4))

- **waveform**: X axis switching logic fixed when axis are not compatible
  ([`e4e1a90`](https://github.com/bec-project/bec_widgets/commit/e4e1a905d19def22f970b364c18c953f00e10389))

### Features

- **waveform**: Async readback update implemented for async devices
  ([`0c6a9f2`](https://github.com/bec-project/bec_widgets/commit/0c6a9f2310df31ddcd68050a17cfbf52c3e2e226))

- **waveform**: Data are taken directly from ScanItem which is defined from scan_status endpoint;
  scan update is triggered from scan_segment; plots can be added just specifying y_name -> best
  effort for setting x reported device
  ([`b8717f1`](https://github.com/bec-project/bec_widgets/commit/b8717f13276734dd655ab03cd6005985ad5af9fb))

### Refactoring

- **jupyter_console_window**: Added more examples of waveforms
  ([`fc935d9`](https://github.com/bec-project/bec_widgets/commit/fc935d9fc81067c3a67389ff88ea97da2e0c903e))

- **waveform**: Plot can be prompted without specifying kwargs
  ([`48911e9`](https://github.com/bec-project/bec_widgets/commit/48911e934815923c94edb5ced6042058a11a97f5))

### Testing

- **waveform**: Tests extended
  ([`006992e`](https://github.com/bec-project/bec_widgets/commit/006992e43cc56d56261bc4fd3e9cae9abcab2153))


## v0.83.1 (2024-07-14)

### Bug Fixes

- Replace pyqtdarktheme by qdarkstyle, add 'apply_theme' function (in utils/colors.py)
  ([`8308115`](https://github.com/bec-project/bec_widgets/commit/8308115f3646245d825fc47ab57297d3460bbcf5))

- Spinner: update reference image for widget test, use apply_theme
  ([`63db135`](https://github.com/bec-project/bec_widgets/commit/63db1352ee883d35670b3a692dbe51d6d01872ae))

- Use apply_theme
  ([`2d4249e`](https://github.com/bec-project/bec_widgets/commit/2d4249e73a792fed1c2c7ab79bb8aec38c57466c))

- **toolbar**: Default transparent background
  ([`eab7883`](https://github.com/bec-project/bec_widgets/commit/eab78839792f175b7ac127ca603385c6baa5ff15))

### Testing

- **toolbar**: Added reference pngs for spinner for Darwin
  ([`11a7204`](https://github.com/bec-project/bec_widgets/commit/11a7204c98e0bf211a8721d296b45d24a3102b97))


## v0.83.0 (2024-07-08)

### Bug Fixes

- **bec_widget**: Added cleanup method to bec widget base class
  ([`fd8766e`](https://github.com/bec-project/bec_widgets/commit/fd8766ed87770661da6591aeb4df5abdaf38afc7))

- **terminal**: Added default args to avoid designer crashes on startup
  ([`360d171`](https://github.com/bec-project/bec_widgets/commit/360d17135573e44b80ab517756da3c0b31daab0f))

- **website**: Fixed dummy input
  ([`903ce7d`](https://github.com/bec-project/bec_widgets/commit/903ce7d46b5d37d40486d0fda92d3694d3faca62))

- **widget**: Fixed widget cleanup routine
  ([`2b29e34`](https://github.com/bec-project/bec_widgets/commit/2b29e34b52d056349647bb2fcf649b749a60d292))

### Features

- Added reference utils to compare renderings of widgets
  ([`2988fd3`](https://github.com/bec-project/bec_widgets/commit/2988fd387e6b8076fffec1d57e3ccab89ddb2aeb))

- **designer**: Added option to skip the widget validation for DesignerPluginGenerator
  ([`41bcb80`](https://github.com/bec-project/bec_widgets/commit/41bcb801674ab6c4d6069bba34ffee09c9e665db))

- **widgets**: Added device box with spinner
  ([`1b017ed`](https://github.com/bec-project/bec_widgets/commit/1b017edfad8e78fa079210486123976695b8915c))

### Testing

- **vscode**: Fixed vscode tests for new cleanup routine
  ([`eb26e2a`](https://github.com/bec-project/bec_widgets/commit/eb26e2a11b229a52efe2e6d4fb28d760d3740136))

- **vscode**: Improved vscode test
  ([`5de8804`](https://github.com/bec-project/bec_widgets/commit/5de8804da1e41eafad2472344904b3324438c13b))


## v0.82.2 (2024-07-08)

### Bug Fixes

- **rpc_server**: Pass cli config to server
  ([`90178e2`](https://github.com/bec-project/bec_widgets/commit/90178e2f61fa9dac7d82c0d0db40a9767bb133e6))


## v0.82.1 (2024-07-07)

### Bug Fixes

- **motor_map**: Bug where motors without limits were selected
  ([`c78cd89`](https://github.com/bec-project/bec_widgets/commit/c78cd898f203f950d7cb589eb5609feaa88062cf))

### Refactoring

- **setting_dialog**: Moved to qt_utils
  ([`3826bb3`](https://github.com/bec-project/bec_widgets/commit/3826bb3d9e870e85709b5b20ef09a4d22641280c))

- **toolbar**: Toolbar moved from widgets to qt_utils
  ([`7ffc06f`](https://github.com/bec-project/bec_widgets/commit/7ffc06f3c7ddd86a1681408a75221b9bbadb236b))

### Testing

- **setting_dialog**: Tests added
  ([`74a249b`](https://github.com/bec-project/bec_widgets/commit/74a249bd065d01006cb532bfff2a9bfedb34b592))


## v0.82.0 (2024-07-07)

### Features

- **toggle**: Added angular component-like toggle
  ([`b9bff38`](https://github.com/bec-project/bec_widgets/commit/b9bff38b64b86f06b3bc047922ef9df0c7d32e71))

### Refactoring

- **color_button**: Colorbutton moved to top level of widgets
  ([`fa1e86f`](https://github.com/bec-project/bec_widgets/commit/fa1e86ff07b25d2c47c73117b00765b8e2f25da4))

- **device_input**: Devicecombobox and DeviceLineEdit moved to top layer of widgets
  ([`f048629`](https://github.com/bec-project/bec_widgets/commit/f04862933f049030554086adef3ec9e1aebd3eda))

- **motor_map_widget**: Removed restriction of only PySide6 for widget
  ([`db1cdf4`](https://github.com/bec-project/bec_widgets/commit/db1cdf42806fef6d7c6d2db83528f32df3f9751d))

- **stop_button**: Moved to top layer, plugin added
  ([`f5b8375`](https://github.com/bec-project/bec_widgets/commit/f5b8375fd36e3bb681de571da86a6c0bdb3cb6f0))


## v0.81.2 (2024-07-07)

### Bug Fixes

- **waveform**: Scan_history error check for IndexError
  ([`dd1875e`](https://github.com/bec-project/bec_widgets/commit/dd1875ea5cc18bcef9aad743347a8accf144c08d))


## v0.81.1 (2024-07-07)

### Bug Fixes

- **motor_control**: Temporary remove of motor control widgets
  ([`99114f1`](https://github.com/bec-project/bec_widgets/commit/99114f14f62202e1fd8bf145616fa8c69937ada4))


## v0.81.0 (2024-07-06)

### Features

- **color_button**: Can get colors in RGBA or HEX
  ([`9594be2`](https://github.com/bec-project/bec_widgets/commit/9594be260680d11c8550ff74ffb8d679e5a5b8f6))


## v0.80.1 (2024-07-06)

### Bug Fixes

- **entry_validator**: Check for entry == ""
  ([`61de7e9`](https://github.com/bec-project/bec_widgets/commit/61de7e9e221c766b9fb3ec23246da6a11c96a986))


## v0.80.0 (2024-07-06)

### Features

- **plugins**: Added bec widgets base class
  ([`1aa83e0`](https://github.com/bec-project/bec_widgets/commit/1aa83e0ef1ffe45b01677b0b4590535cb0ca1cff))

- **plugins**: Added support for pyqt6 ui files
  ([`d6d0777`](https://github.com/bec-project/bec_widgets/commit/d6d07771135335cb78dc648508ce573b8970261a))

- **plugins**: Moved plugin dict to dataclass and container
  ([`03819a3`](https://github.com/bec-project/bec_widgets/commit/03819a3d902b4a51f3e882d52aedd971b2a8e127))

- **qt5**: Dropped support for qt5; pyside2 and pyqt5
  ([`fadbf77`](https://github.com/bec-project/bec_widgets/commit/fadbf77866903beff6580802bc203d53367fc7e7))


## v0.79.3 (2024-07-05)

### Bug Fixes

- Add designer plugin classes
  ([`1586ce2`](https://github.com/bec-project/bec_widgets/commit/1586ce2d6cba2bb086b2ef596e724bb9e40ab4f2))

- Changed inheritance to adress qt designer bug in rendering
  ([`e403870`](https://github.com/bec-project/bec_widgets/commit/e403870874bd5e45840a034d6f1b3dd576d9c846))

### Refactoring

- Simplify logic in bec_status_box
  ([`576353c`](https://github.com/bec-project/bec_widgets/commit/576353cfe8c6fd64db561f0b6e2bc951300643d3))


## v0.79.2 (2024-07-04)

### Bug Fixes

- Overwrite closeEvent and call super class
  ([`bc0ef78`](https://github.com/bec-project/bec_widgets/commit/bc0ef7893ef100b71b62101c459655509b534a56))


## v0.79.1 (2024-07-03)

### Bug Fixes

- Use libdir env var to preload Python library, also for Linux platform
  ([`d7718d4`](https://github.com/bec-project/bec_widgets/commit/d7718d4dcb9728c050b6421388af4d484f3741f2))


## v0.79.0 (2024-07-03)

### Bug Fixes

- **motor_map**: Fixed bug with residual trace after changing motors
  ([`aaa0d10`](https://github.com/bec-project/bec_widgets/commit/aaa0d1003d2e94b45bafe4f700852c2c05288aea))

- **toolbar**: Change default color to black to match BECFigure theme
  ([`b8774e0`](https://github.com/bec-project/bec_widgets/commit/b8774e0b0bc43dcd00f94f42539a778e507ca27d))

- **widget_io**: Widget handler adjusted for spinboxes and comboboxes
  ([`3dc0532`](https://github.com/bec-project/bec_widgets/commit/3dc0532df05b6ec0a2522107fa0b1e210ce7d91b))

### Features

- **motor_map**: Method to reset history trace
  ([`5960918`](https://github.com/bec-project/bec_widgets/commit/5960918137dd41cdeb94e50f8abc4f169cf45c11))

- **motor_map_widget**: Standalone MotorMap Widget with toolbar + plugin
  ([`6e75642`](https://github.com/bec-project/bec_widgets/commit/6e756420907d7093557e945bc92bc4cfc0138d07))

### Refactoring

- **toolbar**: Cleanup and adjusted colors
  ([`96863ad`](https://github.com/bec-project/bec_widgets/commit/96863adf53c15112645d20eb6200733617801c6d))


## v0.78.1 (2024-07-02)

### Bug Fixes

- **ui_loader**: Ui loader is compatible with bec plugins
  ([`b787759`](https://github.com/bec-project/bec_widgets/commit/b787759f44486dc7af2c03811efb156041e4b6cb))


## v0.78.0 (2024-07-02)

### Features

- **color_button**: Patched ColorButton from pyqtgraph to be able to be opened in another QDialog
  ([`c36bb80`](https://github.com/bec-project/bec_widgets/commit/c36bb80d6a4939802a4a1c8e5452c7b94bac185e))


## v0.77.0 (2024-07-02)

### Bug Fixes

- **bec_figure**: Full reconstruction with config from other bec figure
  ([`b6e1e20`](https://github.com/bec-project/bec_widgets/commit/b6e1e20b7c8549bb092e981062329e601411dda6))

- **bec_figure**: Waveforms can be initialised from the config; widgets are deleteLater after
  removal
  ([`78673ea`](https://github.com/bec-project/bec_widgets/commit/78673ea11a47aad878128197ae6213925228ed59))

- **figure**: Api cleanup
  ([`008a33a`](https://github.com/bec-project/bec_widgets/commit/008a33a9b192473cc58e90cd6d98c5bcb5f7b8c0))

- **figure**: If/else logic corrected in subplot_factory
  ([`3e78723`](https://github.com/bec-project/bec_widgets/commit/3e787234c7274b0698423d7bf9a4c54ec46bad5f))

- **figure**: Subplot methods consolidated; added subplot factory
  ([`4a97105`](https://github.com/bec-project/bec_widgets/commit/4a97105e4bd2ce77d72dfe5f8307dd9ee65b21b0))

- **image**: Image add_custom_image fixed, closes #225
  ([`f0556e4`](https://github.com/bec-project/bec_widgets/commit/f0556e44113ffee66cf735aa2dd758c62cb634f4))

- **image**: Image can be fully reconstructed from config
  ([`797f73c`](https://github.com/bec-project/bec_widgets/commit/797f73c39aa73e07d6311f3de4baea53f6c380e0))

- **image**: Processing of already displayed data; closes #106
  ([`1173510`](https://github.com/bec-project/bec_widgets/commit/1173510105d2d70d7e498c2ac1e122cea3a16597))

- **image_item**: Vrange added int for pydantic model check
  ([`b8f796f`](https://github.com/bec-project/bec_widgets/commit/b8f796fd3fcc15641e8fc6a3ca75c344ce90fc45))

- **motor_map**: Api changes updates current visualisation; motor_map can be initialised from config
  ([`2e2d422`](https://github.com/bec-project/bec_widgets/commit/2e2d422910685a2527a3d961a468c787f771ca44))

- **waveform**: Scatter 2D brush error
  ([`215d59c`](https://github.com/bec-project/bec_widgets/commit/215d59c8bfe7fda9aff8cec8353bef9e1ce2eca1))

### Features

- **bec_connector**: Export config to yaml
  ([`a391f30`](https://github.com/bec-project/bec_widgets/commit/a391f3018c50fee6a4a06884491b957df80c3cd3))

- **utils**: Colors added convertor for rgba to hex
  ([`572f2fb`](https://github.com/bec-project/bec_widgets/commit/572f2fb8110d5cb0e80f3ca45ce57ef405572456))


## v0.76.1 (2024-06-29)

### Bug Fixes

- **plugins**: Fixes and tests for auto-gen plugins
  ([`c42511d`](https://github.com/bec-project/bec_widgets/commit/c42511dd44cc13577e108a6cef3166376e594f54))


## v0.76.0 (2024-06-28)

### Bug Fixes

- Fixed qwidget inheritance for ring progress bar
  ([`0610d2f`](https://github.com/bec-project/bec_widgets/commit/0610d2f9f027f8659e7149f2dfbb316ff30e337d))

### Features

- **designer**: Added support for creating designer plugins automatically
  ([`c1dd0ee`](https://github.com/bec-project/bec_widgets/commit/c1dd0ee1906dba1f2e2ae9ce40a84d55c26a1cce))


## v0.75.0 (2024-06-26)

### Features

- **widgets**: Added simple bec queue widget
  ([`3faee98`](https://github.com/bec-project/bec_widgets/commit/3faee98ec80041a27e4c1f1156178de6f9dcdc63))

### Refactoring

- **dispatcher**: Cleanup
  ([`ca02132`](https://github.com/bec-project/bec_widgets/commit/ca02132c8d18535b37e9192e00459d2aca6ba5cf))


## v0.74.1 (2024-06-26)

### Bug Fixes

- **motor_map**: Motor map can be removed from BECFigure with .remove()
  ([`6b25abf`](https://github.com/bec-project/bec_widgets/commit/6b25abff70280271e2eeb70450553c05d4b7c99c))

- **rings**: Rings properties updated right after setting
  ([`c8b7367`](https://github.com/bec-project/bec_widgets/commit/c8b7367815b095f8e4aa8b819481efb701f2e542))

### Build System

- Added missing pytest-bec-e2e dependency; closes #219
  ([`56fdae4`](https://github.com/bec-project/bec_widgets/commit/56fdae42757bdb9fa301c1e425a77e98b6eaf92b))

- Fixed dependency ranges; closes #135
  ([`e6a06c9`](https://github.com/bec-project/bec_widgets/commit/e6a06c9f43e0ad6bbfcfa550a2f580d2a27aff66))

### Chores

- Sorted dependencies alphabetically
  ([`21c807f`](https://github.com/bec-project/bec_widgets/commit/21c807f35831fdd1ef2e488ab90edae4719f0cb7))

### Documentation

- Fixed doc string
  ([`f979a63`](https://github.com/bec-project/bec_widgets/commit/f979a63d3d1a008f80e500510909750878ff4303))

### Testing

- **bec_figure**: Tests for removing widgets with rpc e2e
  ([`a268caa`](https://github.com/bec-project/bec_widgets/commit/a268caaa30711fcc7ece542d24578d74cbf65c77))


## v0.74.0 (2024-06-25)

### Documentation

- **becfigure**: Docs added
  ([`a51b15d`](https://github.com/bec-project/bec_widgets/commit/a51b15da3f5e83e0c897a0342bdb05b9c677a179))

### Features

- **waveform1d**: Dap LMFit model can be added to plot
  ([`1866ba6`](https://github.com/bec-project/bec_widgets/commit/1866ba66c8e3526661beb13fff3e13af6a0ae562))

### Testing

- **waveform1d**: Dap e2e test added
  ([`7271b42`](https://github.com/bec-project/bec_widgets/commit/7271b422f98ef9264970d708811c414b69a644db))


## v0.73.2 (2024-06-25)

### Bug Fixes

- **rpc**: Remove of calling "close" and waiting for gui_is_alive
  ([`f75fc19`](https://github.com/bec-project/bec_widgets/commit/f75fc19c5b10022763252917ca473f404a25165a))

- **rpc**: Trigger shutdown of server when gui is terminated
  ([`acc1318`](https://github.com/bec-project/bec_widgets/commit/acc13183e28030e3ca9af21bb081e1eed081622b))

- **vscode**: Only run terminate if the process is still alive
  ([`7120f3e`](https://github.com/bec-project/bec_widgets/commit/7120f3e93b054b788f15e2d5bcd688e3c140c1ce))


## v0.73.1 (2024-06-25)

### Bug Fixes

- **ringprogressbar**: Removed hard-coded endpoint strings
  ([`1de3cbf`](https://github.com/bec-project/bec_widgets/commit/1de3cbf65a1832150917a7549a1bf3efdee6371a))


## v0.73.0 (2024-06-25)

### Features

- Add new default scaling of image_item
  ([`df812ea`](https://github.com/bec-project/bec_widgets/commit/df812eaad5989f2930dde41d87491868505af946))

### Testing

- Add test for imageitem
  ([`88ecd05`](https://github.com/bec-project/bec_widgets/commit/88ecd05b95974938ef1efff40e81854baf004cb4))


## v0.72.2 (2024-06-25)

### Bug Fixes

- **designer**: Fixed designer for pyenv and venv; closes #237
  ([`e631fc1`](https://github.com/bec-project/bec_widgets/commit/e631fc15d8707b73d58cb64316e115a7e43961ea))


## v0.72.1 (2024-06-24)

### Bug Fixes

- Renamed spiral progress bar to ring progress bar; closes #235
  ([`e5c0087`](https://github.com/bec-project/bec_widgets/commit/e5c0087c9aed831edbe1c172746325a772a3bafa))

### Testing

- Bugfix to prohibit leackage of mock
  ([`4348ed1`](https://github.com/bec-project/bec_widgets/commit/4348ed1bb2182da6bdecaf372d6db85279e60af8))


## v0.72.0 (2024-06-24)

### Features

- **connector**: Added threadpool wrapper
  ([`4ca1efe`](https://github.com/bec-project/bec_widgets/commit/4ca1efeeb8955604069f7b98374c7f82e1a8da67))


## v0.71.1 (2024-06-23)

### Bug Fixes

- Don't print exception if the auto-update module cannot be found in plugins
  ([`860517a`](https://github.com/bec-project/bec_widgets/commit/860517a3211075d1f6e2af7fa6a567b9e0cd77f3))


## v0.71.0 (2024-06-23)

### Bug Fixes

- **cleanup**: Cleanup added to device_input widgets and scan_control
  ([`8badb6a`](https://github.com/bec-project/bec_widgets/commit/8badb6adc1d003dbf0b2b1a800c34821f3fc9aa3))

- **scan_control**: Adapted widget to scan BEC gui config
  ([`8b822e0`](https://github.com/bec-project/bec_widgets/commit/8b822e0fa8e28f080b9a4bf81948a7280a4c07bf))

- **scan_control**: Added default min limit for args bundle if specified
  ([`ec4574e`](https://github.com/bec-project/bec_widgets/commit/ec4574ed5c2c85ea6fbbe2b98f162a8e1220653b))

- **scan_control**: Argbox delete later added to prevent overlapping gui if scan changed
  ([`7ce3a83`](https://github.com/bec-project/bec_widgets/commit/7ce3a83c58cb69c2bf7cb7f4eaba7e6a2ca6c546))

- **scan_control**: Only scans with defined gui_config are allowed
  ([`6dff187`](https://github.com/bec-project/bec_widgets/commit/6dff1879c4178df0f8ebfd35101acdebb028d572))

- **scan_control**: Scan_control.py combatible with the newest BEC versions, test disabled
  ([`67d398c`](https://github.com/bec-project/bec_widgets/commit/67d398caf74e08ab25a70cc5d85a5f0c2de8212d))

- **scan_group_box**: Added row counter based on widgets
  ([`37682e7`](https://github.com/bec-project/bec_widgets/commit/37682e7b8a6ede38308880d285e41a948d6fe831))

- **WidgetIO**: Find handlers within base classes
  ([`ca85638`](https://github.com/bec-project/bec_widgets/commit/ca856384f380dabf28d43f1cd48511af784c035b))

### Features

- **scan_group_box**: Scan box for args and kwargs separated from ScanControlGUI code
  ([`d8cf441`](https://github.com/bec-project/bec_widgets/commit/d8cf44134c30063e586771f9068947fef7a306d1))

### Refactoring

- **device_line_edit**: Renamed default_device to default
  ([`4e2c9df`](https://github.com/bec-project/bec_widgets/commit/4e2c9df6a4979d935285fd7eba17fd7fd455a35c))

### Testing

- **scan_control**: Tests added
  ([`56e74a0`](https://github.com/bec-project/bec_widgets/commit/56e74a0e7da72d18e89bc30d1896dbf9ef97cd6b))


## v0.70.0 (2024-06-21)

### Bug Fixes

- **bec-desiger+plugins**: Imports fixed, PYSIDE6 check to not enable run plugins with pyqt6
  ([`50b3422`](https://github.com/bec-project/bec_widgets/commit/50b3422528d46d74317e8c903b6286e868ab7fe0))

### Documentation

- Fix typo in link
  ([`fdf11d8`](https://github.com/bec-project/bec_widgets/commit/fdf11d8147750e379af9b17792761a267b49ae53))

### Features

- Added entry point for bec-designer
  ([`36391db`](https://github.com/bec-project/bec_widgets/commit/36391db60735d57b371211791ddf8d3d00cebcf1))

- **bec-designer**: Automatic plugin discovery
  ([`4639eee`](https://github.com/bec-project/bec_widgets/commit/4639eee0b975ebd7a946e0e290449f5b88c372eb))

- **device_combobox**: Plugin added to bec-designer
  ([`e483b28`](https://github.com/bec-project/bec_widgets/commit/e483b282db20a81182b87938ea172654092419b5))

- **device_line_edit**: Plugin added to bec-designer
  ([`b4b27ae`](https://github.com/bec-project/bec_widgets/commit/b4b27aea3d8c08fa3d5d5514c69dbde32721d1dc))

- **utils/bec-designer**: Added startup script to launched QtDesigner compatible with conda
  environments
  ([`5362334`](https://github.com/bec-project/bec_widgets/commit/5362334ff3b07fc83653323a084a4b6946bade96))


## v0.69.0 (2024-06-21)

### Bug Fixes

- **generate_cli**: Fixed rpc generate for classes without user access; closes #226
  ([`925c893`](https://github.com/bec-project/bec_widgets/commit/925c893f3ff4337fc8b4d237c8ffc19a597b0996))

### Features

- **widgets**: Added vscode widget
  ([`48ae950`](https://github.com/bec-project/bec_widgets/commit/48ae950d57b454307ce409e2511f7b7adf3cfc6b))


## v0.68.0 (2024-06-21)

### Bug Fixes

- Do not create 'BECClient' logger when instantiating BECDispatcher
  ([`f7d0b07`](https://github.com/bec-project/bec_widgets/commit/f7d0b0768ace42a33e2556bb33611d4f02e5a6d9))

- Ignore GUI server output (any output will go to log file)
  ([`ce37416`](https://github.com/bec-project/bec_widgets/commit/ce374163cab87a92847409051739777bc505a77b))

If a logger is given to log `_start_log_process`, the server stdout and stderr streams will be
  redirected as log entries with levels DEBUG or ERROR in their parent process

### Features

- Add logger for BEC GUI server
  ([`630616e`](https://github.com/bec-project/bec_widgets/commit/630616ec729f60aa0b4d17a9e0379f9c6198eb96))

- Bec-gui-server: redirect stdout and stderr (if any) as proper debug and error log entries
  ([`d1266a1`](https://github.com/bec-project/bec_widgets/commit/d1266a1ce148ff89557a039e3a182a87a3948f49))

- Properly handle SIGINT (ctrl-c) in BEC GUI server -> calls qapplication.quit()
  ([`3644f34`](https://github.com/bec-project/bec_widgets/commit/3644f344da2df674bc0d5740c376a86b9d0dfe95))


## v0.67.0 (2024-06-21)

### Documentation

- Add widget to documentation
  ([`6fa1c06`](https://github.com/bec-project/bec_widgets/commit/6fa1c06053131dabd084bb3cf13c853b5d3ce833))

### Features

- Introduce BECStatusBox Widget
  ([`443b6c1`](https://github.com/bec-project/bec_widgets/commit/443b6c1d7b02c772fda02e2d1eefd5bd40249e0c))

### Refactoring

- Change inheritance to QTreeWidget from QWidget
  ([`d2f2b20`](https://github.com/bec-project/bec_widgets/commit/d2f2b206bb0eab60b8a9b0d0ac60a6b7887fa6fb))

### Testing

- Add test suite for bec_status_box and status_item
  ([`5d4ca81`](https://github.com/bec-project/bec_widgets/commit/5d4ca816cdedec4c88aba9eb326f85392504ea1c))


## v0.66.1 (2024-06-20)

### Bug Fixes

- Fixed shutdown for pyside
  ([`2718bc6`](https://github.com/bec-project/bec_widgets/commit/2718bc624731301756df524d0d5beef6cb1c1430))


## v0.66.0 (2024-06-20)

### Features

- **rpc**: Discover widgets automatically
  ([`ef25f56`](https://github.com/bec-project/bec_widgets/commit/ef25f5638032f931ceb292540ada618508bb2aed))


## v0.65.2 (2024-06-20)

### Bug Fixes

- **pyqt**: Webengine must be imported before qcoreapplication
  ([`cbbd23a`](https://github.com/bec-project/bec_widgets/commit/cbbd23aa33095141e4c265719d176c4aa8c25996))


## v0.65.1 (2024-06-20)

### Bug Fixes

- Prevent segfault by closing the QCoreApplication, if any
  ([`fa344a5`](https://github.com/bec-project/bec_widgets/commit/fa344a5799b07a2d8ace63cc7010b69bc4ed6f1d))


## v0.65.0 (2024-06-20)

### Bug Fixes

- **device_input_base**: Bug with setting config and overwriting default device and filter
  ([`d79f7e9`](https://github.com/bec-project/bec_widgets/commit/d79f7e9ccde03dc77819ca556c79736d30f7821a))

### Features

- **device_combobox**: Deviceinputbase and DeviceComboBox added
  ([`430b282`](https://github.com/bec-project/bec_widgets/commit/430b282039806e3fbc6cf98e958861a065760620))

- **device_input**: Devicelineedit with QCompleter added
  ([`50e41ff`](https://github.com/bec-project/bec_widgets/commit/50e41ff26160ec26d77feb6d519e4dad902a9b9b))

### Testing

- **device_input**: Tests added
  ([`1a0a98a`](https://github.com/bec-project/bec_widgets/commit/1a0a98a45367db414bed813bbd346b3e1ae8d550))


## v0.64.2 (2024-06-19)

### Bug Fixes

- **client_utils**: Added close rpc command to shutdown of gui from bec_ipython_client
  ([`e5a7d47`](https://github.com/bec-project/bec_widgets/commit/e5a7d47b21cbf066f740f1d11d7c9ea7c70f3080))


## v0.64.1 (2024-06-19)

### Bug Fixes

- **widgets**: Removed widget module import of sub widgets
  ([`216511b`](https://github.com/bec-project/bec_widgets/commit/216511b951ff0e15b6d7c70133095f3ac45c23f4))

### Refactoring

- **utils**: Moved get_rpc_widgets to plugin_utils
  ([`6dabbf8`](https://github.com/bec-project/bec_widgets/commit/6dabbf874fbbdde89c34a7885bf95aa9c895a28b))

### Testing

- Moved rpc_classes test
  ([`b3575eb`](https://github.com/bec-project/bec_widgets/commit/b3575eb06852b456cde915dfda281a3e778e3aeb))


## v0.64.0 (2024-06-19)

### Bug Fixes

- **plot_base**: Font size is set with setScale which is scaling the whole legend window
  ([`5d66720`](https://github.com/bec-project/bec_widgets/commit/5d6672069ea1cbceb62104f66c127e4e3c23e4a4))

### Continuous Integration

- Add job optional dependency check
  ([`27426ce`](https://github.com/bec-project/bec_widgets/commit/27426ce7a52b4cbad7f3bef114d6efe6ad73bd7f))

### Documentation

- Fix links in developer section
  ([`9e16f2f`](https://github.com/bec-project/bec_widgets/commit/9e16f2faf9c59a5d36ae878512c5a910cca31e69))

- Refactor developer section, add widget tutorial
  ([`2a36d93`](https://github.com/bec-project/bec_widgets/commit/2a36d9364f242bf42e4cda4b50e6f46aa3833bbd))

### Features

- Add option to change size of the fonts
  ([`ea805d1`](https://github.com/bec-project/bec_widgets/commit/ea805d1362fc084d3b703b6f81b0180072f0825d))

### Testing

- Add tests
  ([`140ad83`](https://github.com/bec-project/bec_widgets/commit/140ad83380808928edf7953e23c762ab72a0a1e9))


## v0.63.2 (2024-06-14)

### Bug Fixes

- Do not import "server" in client, prevents from having trouble with QApplication creation order
  ([`6f96498`](https://github.com/bec-project/bec_widgets/commit/6f96498de66358b89f3a2035627eed2e02dde5a1))

Like with QtWebEngine


## v0.63.1 (2024-06-13)

### Bug Fixes

- Just terminate the remote process in close() instead of communicating
  ([`9263f8e`](https://github.com/bec-project/bec_widgets/commit/9263f8ef5c17ae7a007a1a564baf787b39061756))

The proper finalization sequence will be executed by the remote process on SIGTERM


## v0.63.0 (2024-06-13)

### Documentation

- Add documentation
  ([`bc709c4`](https://github.com/bec-project/bec_widgets/commit/bc709c4184c985d4e721f9ea7d1b3dad5e9153a7))

### Features

- Add textbox widget
  ([`d9d4e3c`](https://github.com/bec-project/bec_widgets/commit/d9d4e3c9bf73ab2a5629c2867b50fc91e69489ec))

### Refactoring

- Add pydantic config, add change_theme
  ([`6b8432f`](https://github.com/bec-project/bec_widgets/commit/6b8432f5b20a71175a3537b5f6832b76e3b67d73))

### Testing

- Add test for text box
  ([`b49462a`](https://github.com/bec-project/bec_widgets/commit/b49462abeb186e56bac79d2ef0b0add1ef28a1a5))


## v0.62.0 (2024-06-12)

### Features

- Implement non-polling, interruptible waiting of gui instruction response with timeout
  ([`abc6caa`](https://github.com/bec-project/bec_widgets/commit/abc6caa2d0b6141dfbe1f3d025f78ae14deddcb3))


## v0.61.0 (2024-06-12)

### Features

- **widgets/stop_button**: General stop button added
  ([`61ba08d`](https://github.com/bec-project/bec_widgets/commit/61ba08d0b8df9f48f5c54c7c2b4e6d395206e7e6))

### Refactoring

- Improve labe of auto_update script
  ([`40b5688`](https://github.com/bec-project/bec_widgets/commit/40b568815893cd41af3531bb2e647ca1e2e315f4))


## v0.60.0 (2024-06-08)

### Bug Fixes

- Added bec_ipython_client as dependency; needed for jupyter widget
  ([`006a089`](https://github.com/bec-project/bec_widgets/commit/006a0894b85cba3b2773737ed6fe3e92c81cdee0))

- Removed BECConnector from rpc client interface
  ([`6428e38`](https://github.com/bec-project/bec_widgets/commit/6428e38ab94c15a2c904e75cc6404bb6d0394e04))

- **bec_connector**: Field validator should be a classmethod
  ([`867720a`](https://github.com/bec-project/bec_widgets/commit/867720a897b6713bd0df9af71ffdd11a6a380f7d))

- **BECFigure**: Removed duplicated user access for plot
  ([`954c576`](https://github.com/bec-project/bec_widgets/commit/954c576131f7deac669ddf9f51eeb1d41b6f92b7))

### Continuous Integration

- Added git fetch for target branch
  ([`fc4f4f8`](https://github.com/bec-project/bec_widgets/commit/fc4f4f81ad1be99cf5112f2188a46c5bed2679ee))

- Cleanup
  ([`11173b9`](https://github.com/bec-project/bec_widgets/commit/11173b9c0a7dc4b36e35962042e5b86407da49f1))

- Fixed pylint-check
  ([`6b1d582`](https://github.com/bec-project/bec_widgets/commit/6b1d5827d6599f06a3acd316060a8d25f0686d54))

### Features

- Added entry point for bw-generate-cli
  ([`1c7f491`](https://github.com/bec-project/bec_widgets/commit/1c7f4912ce5998e666276969bf4af8656d619a91))

- Added isort to bw-generate-cli
  ([`f0391f5`](https://github.com/bec-project/bec_widgets/commit/f0391f59c9eb0a51b693fccfe2e399e869d35dda))

- **cli**: Auto-discover rpc-enabled widgets
  ([`df1be10`](https://github.com/bec-project/bec_widgets/commit/df1be10057a5e85a3f35bef1c1b27366b6727276))

### Refactoring

- Disabled pylint for auto-gen client
  ([`b15816c`](https://github.com/bec-project/bec_widgets/commit/b15816ca9fd3e4ae87cca5fcfe029b4dfca570ca))

- Minor cleanup
  ([`3adf6cf`](https://github.com/bec-project/bec_widgets/commit/3adf6cfd586355c8b8ce7fdc9722f868e22287c5))

- **dock**: Parent_dock_area changed to orig_area (native for pyqtgraph)
  ([`2b40602`](https://github.com/bec-project/bec_widgets/commit/2b40602bdc593ece0447ec926c2100414bd5cf67))

- **isort**: Added bec_widgets as known first party package
  ([`9c5a471`](https://github.com/bec-project/bec_widgets/commit/9c5a471234ed2928e4527b079436db2a807c5f6f))

### Testing

- Added missing pylint statement to header
  ([`f662985`](https://github.com/bec-project/bec_widgets/commit/f6629852ebc2b4ee239fa560cc310a5ae2627cf7))


## v0.59.1 (2024-06-07)

### Bug Fixes

- **curve**: Set_color_map_z typo fixed in user access
  ([`e7838b0`](https://github.com/bec-project/bec_widgets/commit/e7838b0f2fc23b0a232ed7d68fbd7f3493a91b9e))


## v0.59.0 (2024-06-07)

### Build System

- Added webengine dependency
  ([`d56c549`](https://github.com/bec-project/bec_widgets/commit/d56c5493cd28f379d04a79d90b01c73b0760da1b))

### Continuous Integration

- Added webengine dependencies
  ([`2d79ef8`](https://github.com/bec-project/bec_widgets/commit/2d79ef8fe5e52c61f4a78782770377cd6b41958b))

- Merged additional tests to parallel matrix job
  ([`178fe4d`](https://github.com/bec-project/bec_widgets/commit/178fe4d2da3a959f7cd90e7ea0f47314dc1ef4ed))

### Documentation

- Added website docs
  ([`cf6e5a4`](https://github.com/bec-project/bec_widgets/commit/cf6e5a40fc8320e9898a446a5bf14b77e94ef013))

### Features

- **widget**: Added simple website widget with rpc
  ([`64abd67`](https://github.com/bec-project/bec_widgets/commit/64abd67b9b416bff9c89880b248d6e8639aa1e70))


## v0.58.1 (2024-06-07)

### Bug Fixes

- **dock**: New dock can be detached upon creation
  ([`02a2608`](https://github.com/bec-project/bec_widgets/commit/02a26086c4540127a11c235cba30afc4fd712007))


## v0.58.0 (2024-06-07)

### Bug Fixes

- Bar colormap dynamic setting
  ([`67fd5e8`](https://github.com/bec-project/bec_widgets/commit/67fd5e8581f60fe64027ac57f1f12cefa4d28343))

- Formatting isort
  ([`bf699ec`](https://github.com/bec-project/bec_widgets/commit/bf699ec1fbe2aacd31854e84fb0438c336840fcf))

- **curve**: 2d scatter updated if color_map_z is changed
  ([`6985ff0`](https://github.com/bec-project/bec_widgets/commit/6985ff0fcef9791b53198206ec8cbccd1d65ef99))

- **curve**: Color_map_z setting works
  ([`33f7be4`](https://github.com/bec-project/bec_widgets/commit/33f7be42c512402dab3fdd9781a8234e3ec5f4ba))

### Features

- **utils.colors**: General color validators
  ([`3094632`](https://github.com/bec-project/bec_widgets/commit/30946321348abc349fb4003dc39d0232dc19606c))

### Testing

- **color**: Validation tests added
  ([`c0ddece`](https://github.com/bec-project/bec_widgets/commit/c0ddeceeeabacbf33019a8f24b18821926dc17ac))


## v0.57.7 (2024-06-07)

### Bug Fixes

- Add model_config to pydantic models to allow runtime checks after creation
  ([`ca5e8d2`](https://github.com/bec-project/bec_widgets/commit/ca5e8d2fbbffbf221cc5472710fef81a33ee29d6))

### Documentation

- Added schema of BECDockArea and BECFigure
  ([`828067f`](https://github.com/bec-project/bec_widgets/commit/828067f486a905eb4678538df58e2bdd6c770de1))


## v0.57.6 (2024-06-06)

### Bug Fixes

- **bar**: Docstrings extended
  ([`edb1775`](https://github.com/bec-project/bec_widgets/commit/edb1775967c3ff0723d0edad2b764f1ffc832b7c))


## v0.57.5 (2024-06-06)

### Bug Fixes

- **plot_base**: .plot removed from plot_base.py, because there is no use case for it
  ([`82e2c89`](https://github.com/bec-project/bec_widgets/commit/82e2c898d2e26f786b2d481f85c647472675e75b))

- **waveform**: Added .plot method with the same signature as BECFigure.plot
  ([`8479caf`](https://github.com/bec-project/bec_widgets/commit/8479caf53a7325788ca264e5bd9aee01f1d4c5a0))

### Documentation

- **figure**: Docs adjusted to be compatible with new signature
  ([`c037b87`](https://github.com/bec-project/bec_widgets/commit/c037b87675af91b26e8c7c60e76622d4ed4cf5d5))

### Refactoring

- **figure**: Logic for .add_image and .image consolidated; logic for .add_plot and .plot
  consolidated
  ([`52bc322`](https://github.com/bec-project/bec_widgets/commit/52bc322b2b8d3ef92ff3480e61bddaf32464f976))


## v0.57.4 (2024-06-06)

### Bug Fixes

- **docks**: Docks widget_list adn dockarea panels return values fixed
  ([`ffae5ee`](https://github.com/bec-project/bec_widgets/commit/ffae5ee54e6b43da660131092452adff195ba4fb))

- **docks**: Set_title do update dock internal _name now
  ([`15cbc21`](https://github.com/bec-project/bec_widgets/commit/15cbc21e5bb3cf85f5822d44a2b3665b5aa2f346))


## v0.57.3 (2024-06-06)

### Bug Fixes

- **ring**: Automatic updates are disabled uf user specify updates manually with .set_update;
  'scan_progres' do not reset number of rings
  ([`e883dba`](https://github.com/bec-project/bec_widgets/commit/e883dbad814dbcc0a19c341041c6d836e58a5918))

- **ring**: Enable_auto_updates(true) do not reset properties of already setup bars
  ([`a2abad3`](https://github.com/bec-project/bec_widgets/commit/a2abad344f4c0039516eb60a825afb6822c5b19a))

- **ring**: Set_min_max accepts floats
  ([`d44b1cf`](https://github.com/bec-project/bec_widgets/commit/d44b1cf8b107cf02deedd9154b77d01c7f9ed05d))

- **ring**: Set_update changed to Literals, no need to specify endpoint manually
  ([`c5b6499`](https://github.com/bec-project/bec_widgets/commit/c5b6499e41eb1495bf260436ca3e1b036182c360))

### Documentation

- Added auto update; closes #206
  ([`32da803`](https://github.com/bec-project/bec_widgets/commit/32da803df9f7259842c43e85ba9a0ce29a266d06))

- Cleanup
  ([`07d60cf`](https://github.com/bec-project/bec_widgets/commit/07d60cf7355d2edadb3c5ef8b86607d74b360455))

- Fixed syntax of add_widget
  ([`a951ebf`](https://github.com/bec-project/bec_widgets/commit/a951ebf1be6c086d094aa8abef5e0dfd1b3b8558))

- **bar**: Docs updated
  ([`4be0d14`](https://github.com/bec-project/bec_widgets/commit/4be0d14b7445c2322c2aef86257db168a841265c))


## v0.57.2 (2024-06-06)

### Bug Fixes

- Accept scalars or numpy arrays of 1 element
  ([`2a88e17`](https://github.com/bec-project/bec_widgets/commit/2a88e17b23436c55d25b7d3449e4af3a7689661c))

- Rpc_server_dock fixture now spawns the server process
  ([`cd9fc46`](https://github.com/bec-project/bec_widgets/commit/cd9fc46ff8a947242c8c28adcd73d7de60b11c44))

- **test/e2e**: Autoupdate e2e rewritten
  ([`e1af5ca`](https://github.com/bec-project/bec_widgets/commit/e1af5ca60f0616835f9f41d84412f29dc298c644))

- **test/e2e**: Dockarea and dock e2e tests changed to check asserts against config_dict
  ([`5c6ba65`](https://github.com/bec-project/bec_widgets/commit/5c6ba65469863ea1e6fc5abdc742650e20eba9b9))

- **test/e2e**: Spiral_progress_bar e2e tests rewritten to use config_dict
  ([`7fb31fc`](https://github.com/bec-project/bec_widgets/commit/7fb31fc4d762ff4ca839971b3092a084186f81b8))

### Refactoring

- Move _get_output and _start_plot_process at the module level
  ([`69f4371`](https://github.com/bec-project/bec_widgets/commit/69f4371007c66aee6b7521a6803054025adf8c92))


## v0.57.1 (2024-06-06)

### Bug Fixes

- Tests references to add_widget_bec refactored
  ([`f51b25f`](https://github.com/bec-project/bec_widgets/commit/f51b25f0af4ab8b0a75ee48a40bfbb079c16e9d1))

- **dock**: Add_widget and add_widget_bec consolidated
  ([`8ae323f`](https://github.com/bec-project/bec_widgets/commit/8ae323f5c3c0d9d0f202d31d5e8374a272a26be2))

### Documentation

- Docs refactored from add_widget_bec to add_widget
  ([`c3f4845`](https://github.com/bec-project/bec_widgets/commit/c3f4845b4f95005ff737fed5542600b0b9a9cc2b))


## v0.57.0 (2024-06-05)

### Documentation

- Extend user documentation for BEC Widgets
  ([`4160f3d`](https://github.com/bec-project/bec_widgets/commit/4160f3d6d7ec1122785b5e3fdfc4afe67a95e9a1))

### Features

- **widgets/console**: Becjupyterconsole added
  ([`8c03034`](https://github.com/bec-project/bec_widgets/commit/8c03034acf6b3ed1e346ebf1b785d41068513cc5))


## v0.56.3 (2024-06-05)

### Bug Fixes

- Fixed support for auto updates
  ([`131f49d`](https://github.com/bec-project/bec_widgets/commit/131f49da8ea65af4d44b50e81c1acfc29cd92093))

### Continuous Integration

- Increased verbosity for e2e tests
  ([`4af1abe`](https://github.com/bec-project/bec_widgets/commit/4af1abe4e15b62d2f7e70bf987a1a7d8694ef4d5))


## v0.56.2 (2024-06-05)

### Bug Fixes

- **bar**: Ring saves current value in config
  ([`9648e3e`](https://github.com/bec-project/bec_widgets/commit/9648e3ea96a4109be6be694d855151ed6d3ad661))

- **dock**: Dock saves configs of all children widgets
  ([`4be756a`](https://github.com/bec-project/bec_widgets/commit/4be756a8676421c3a3451458995232407295df84))

- **dock_area**: Save/restore state is saved in config
  ([`46face0`](https://github.com/bec-project/bec_widgets/commit/46face0ee59122f04cb383da685a6658beeeb389))

- **figure**: Added correct types of configs to subplot widgets
  ([`6f3b1ea`](https://github.com/bec-project/bec_widgets/commit/6f3b1ea985c18929b9bab54239eeb600f03b274a))

### Documentation

- Restructured docs layout
  ([`3c9181d`](https://github.com/bec-project/bec_widgets/commit/3c9181d93d68faa4efb3b91c486ca9ca935975a0))


## v0.56.1 (2024-06-04)

### Bug Fixes

- **spiral_progress_bar**: Endpoint is always stored as a string in the RingConnection Config
  ([`d253991`](https://github.com/bec-project/bec_widgets/commit/d2539918b296559e1d684344e179775a2423daa9))

- **spiral_progress_bar/rings**: Config min/max values added check for floats
  ([`9d615c9`](https://github.com/bec-project/bec_widgets/commit/9d615c915c8f7cc2ea8f1dc17993b98fe462c682))


## v0.56.0 (2024-05-29)

### Bug Fixes

- Compatibility adjustment to .ui loading and tests for PySide6
  ([`07b99d9`](https://github.com/bec-project/bec_widgets/commit/07b99d91a57a645cddd76294f48d78773e4c9ea5))

- **examples**: Outdated examples removed (mca_plot.py, stream_plot.py, motor_example.py)
  ([`ddc9510`](https://github.com/bec-project/bec_widgets/commit/ddc9510c2ba8dadf291809eeb5b135a105259492))

### Build System

- Added pyside6 as dependency
  ([`db301b1`](https://github.com/bec-project/bec_widgets/commit/db301b1be27bba76c8bb21fbff93cb4902b592a5))

### Continuous Integration

- Added tests for pyside6, pyqt6 and pyqt5, default test and e2e is python 3.11 and pyqt6
  ([`855be35`](https://github.com/bec-project/bec_widgets/commit/855be3551a1372bcbebba6f8930903f99202bbca))

### Documentation

- **examples**: Example apps section deleted
  ([`ad208a5`](https://github.com/bec-project/bec_widgets/commit/ad208a5ef8495c45a8b83a4850ba9a1041b42717))

### Features

- **utils/ui_loader**: Universal ui loader for pyside/pyqt
  ([`0fea8d6`](https://github.com/bec-project/bec_widgets/commit/0fea8d606574fa99dda3b117da5d5209c251f694))


## v0.55.0 (2024-05-24)

### Features

- **widgets/progressbar**: Spiralprogressbar added with rpc interface
  ([`76bd0d3`](https://github.com/bec-project/bec_widgets/commit/76bd0d339ac9ae9e8a3baa0d0d4e951ec1d09670))


## v0.54.0 (2024-05-24)

### Build System

- Added pyqt6 as sphinx build dependency
  ([`a47a8ec`](https://github.com/bec-project/bec_widgets/commit/a47a8ec413934cf7fce8d5b7a5913371d4b3b4a5))

### Features

- **figure**: Changes to support direct plot functionality
  ([`fc4d0f3`](https://github.com/bec-project/bec_widgets/commit/fc4d0f3bb2a7c2fca9c326d86eb68b305bcd548b))

### Refactoring

- **clean-up**: 1st generation widgets are removed
  ([`edc25fb`](https://github.com/bec-project/bec_widgets/commit/edc25fbf9d5a0321e5f0a80b492b6337df807849))

- **reconstruction**: Repository structure is changed to separate assets needed for each widget
  ([`3455c60`](https://github.com/bec-project/bec_widgets/commit/3455c602361d3b5cc3ff9190f9d2870474becf8a))


## v0.53.3 (2024-05-16)

### Bug Fixes

- Removed apparently unnecessary sleep while waiting for an rpc response
  ([`7d64cac`](https://github.com/bec-project/bec_widgets/commit/7d64cac6610b39d3553ff650354f78ead8ee6b55))


## v0.53.2 (2024-05-15)

### Bug Fixes

- Adapt to bec_lib changes (no more submodules in `__init__.py`)
  ([`5d09a13`](https://github.com/bec-project/bec_widgets/commit/5d09a13d8820a8bdb900733c97593b723a2fce1d))

- Check device class without importing to speed up initial import time
  ([`9f8fbdd`](https://github.com/bec-project/bec_widgets/commit/9f8fbdd5fc13cf2be10eacb41e10cf742864cd92))

- Speed up initial import times using lazy import (from bec_lib)
  ([`d1e6cd3`](https://github.com/bec-project/bec_widgets/commit/d1e6cd388c6c9f345f52d6096d8a75a1fa7e6934))

### Continuous Integration

- Added echo to highlight the current branch
  ([`0490e80`](https://github.com/bec-project/bec_widgets/commit/0490e80c48563e4fb486bce903b3ce1f08863e83))


## v0.53.1 (2024-05-09)

### Bug Fixes

- Docs config
  ([`0f6a5e5`](https://github.com/bec-project/bec_widgets/commit/0f6a5e5fa9530969c98a9266c9ca7b89a378ff70))

### Continuous Integration

- Fixed rtd pages url
  ([`8ff3610`](https://github.com/bec-project/bec_widgets/commit/8ff36105d1e637c429915b4bfc2852d54a3c6f19))


## v0.53.0 (2024-05-09)

### Bug Fixes

- Fixed semver job and upgraded to v9
  ([`32e1a9d`](https://github.com/bec-project/bec_widgets/commit/32e1a9d8472eb1c25d30697d407a8ffecd04e75d))

### Continuous Integration

- Use formatter config of toml file
  ([`5cc816d`](https://github.com/bec-project/bec_widgets/commit/5cc816d0af73e20c648e044a027c589704ab1625))

### Documentation

- Update install instructions
  ([`57ee735`](https://github.com/bec-project/bec_widgets/commit/57ee735e5c2436d45a285507cdc939daa20e8e8f))

### Features

- Moved to pyproject.toml; closes #162
  ([`c86ce30`](https://github.com/bec-project/bec_widgets/commit/c86ce302a964d71ee631f0817609ab5aa0e3ab0f))

### Refactoring

- Applied formatter
  ([`4117fd7`](https://github.com/bec-project/bec_widgets/commit/4117fd7b5b2090ff4fb7ad9e0d92cc87cd13ed5f))


## v0.52.1 (2024-05-08)

### Bug Fixes

- **docstrings**: Docstrings formating fixed for sphinx to properly format readdocs
  ([`7f2f7cd`](https://github.com/bec-project/bec_widgets/commit/7f2f7cd07a14876617cd83cedde8c281fdc52c3a))


## v0.52.0 (2024-05-07)

### Bug Fixes

- **widgets/dock**: Becdockarea close overwrites the default pyqtgraph Container close + minor
  improvements
  ([`ceae979`](https://github.com/bec-project/bec_widgets/commit/ceae979f375ecc33c5c97148f197655c1ca57b6c))

### Continuous Integration

- Fixed support for child pipelines
  ([`e65c7f3`](https://github.com/bec-project/bec_widgets/commit/e65c7f3be895ada407bd358edf67d569d2cab08e))

### Features

- **utils/layout_manager**: Added GridLayoutManager to extend functionalities of native QGridLayout
  ([`fcd6ef0`](https://github.com/bec-project/bec_widgets/commit/fcd6ef0975dc872f69c9d6fb2b8a1ad04a423aae))

- **widget/dock**: Becdock and BECDock area for dockable windows
  ([`d8ff8af`](https://github.com/bec-project/bec_widgets/commit/d8ff8afcd474660a6069bbdab05f10a65f221727))

### Refactoring

- **widget/plots**: Widgetconfig changed to SubplotConfig
  ([`03fa1f2`](https://github.com/bec-project/bec_widgets/commit/03fa1f26d0fa6b58ed05556fb2438d1e62f6c107))


## v0.51.0 (2024-05-07)

### Build System

- **cli**: Changed repo name to bec_widgets
  ([`799ea55`](https://github.com/bec-project/bec_widgets/commit/799ea554de9a7f3720d100be4886a63f02c6a390))

- **setup**: Fakeredis added to dev env
  ([`df32350`](https://github.com/bec-project/bec_widgets/commit/df323504fea024a97304d96c2e39e61450714069))

- **setup**: Pyqt6 version is set to 6.7
  ([`0ab8aa3`](https://github.com/bec-project/bec_widgets/commit/0ab8aa3a2fe51b5c38b25fca44c1c422bb42478d))

### Continuous Integration

- Added rule for parent-child pipelines
  ([`e085125`](https://github.com/bec-project/bec_widgets/commit/e0851250eecb85503db929d37f75d2ba366308a6))

### Features

- **utils**: Added plugin helper to find and load
  ([`5ece269`](https://github.com/bec-project/bec_widgets/commit/5ece269adb0e9b0c2a468f1dfbaa6212e86d3561))


## v0.50.2 (2024-04-30)

### Bug Fixes

- 'disconnect_slot' has to be symmetric with 'connect_slot' regarding QtThreadSafeCallback
  ([`0dfcaa4`](https://github.com/bec-project/bec_widgets/commit/0dfcaa4b708948af0a40ec7cf34d03ff1e96ffac))


## v0.50.1 (2024-04-29)

### Bug Fixes

- **cli**: Becfigure takes the port to connect to redis from the current BECClient, supporting
  plugins
  ([`57cb136`](https://github.com/bec-project/bec_widgets/commit/57cb136a098e87a452414bf44e627edb562f6799))


## v0.50.0 (2024-04-29)

### Bug Fixes

- **plots**: Cleanup policy reviewed for children items
  ([`8f20a0b`](https://github.com/bec-project/bec_widgets/commit/8f20a0b3b1b5dd117b36b45645717190b9ee9cbf))

- **rpc/client_utils**: Getoutput more transparent + error handling
  ([`6b6a6b2`](https://github.com/bec-project/bec_widgets/commit/6b6a6b2249f24d3d02bd5fcd7ef1c63ed794c304))

- **rpc_register**: Thread lock for listign all connections
  ([`2ca3267`](https://github.com/bec-project/bec_widgets/commit/2ca32675ec3f00137e2140259db51f6e5aa7bb71))

- **widgets/figure**: Access pattern changed for getting widgets by coordinates for rpc
  ([`13c018a`](https://github.com/bec-project/bec_widgets/commit/13c018a79704a7497c140df57179d294e43ecffa))

### Features

- **plots**: Universal cleanup and remove also for children items
  ([`381d713`](https://github.com/bec-project/bec_widgets/commit/381d713837bb9217c58ba1d8b89691aa35c9f5ec))

- **rpc/rpc_register**: Singleton rpc register for all rpc connections for session
  ([`a898e7e`](https://github.com/bec-project/bec_widgets/commit/a898e7e4f14e9ae854703dddbd1eb8c50cb640ff))

### Testing

- **cli/rpc_register**: E2e RPCRegister
  ([`4f261be`](https://github.com/bec-project/bec_widgets/commit/4f261be4c7cfe54501443d031f9266f4f838f6e2))

- **cli/rpc_register**: Rpc_register tests added
  ([`40eb75f`](https://github.com/bec-project/bec_widgets/commit/40eb75f85a4d99d498b086a37e799276a9d2ac3f))


## v0.49.1 (2024-04-26)

### Bug Fixes

- **widgets/editor**: Qscintilla editor removed
  ([`ab85374`](https://github.com/bec-project/bec_widgets/commit/ab8537483da6c87cb9a0b0f01706208c964f292d))

### Build System

- **pyqt6**: Fixing PyQt6-Qt6 package to 6.6.3
  ([`a222298`](https://github.com/bec-project/bec_widgets/commit/a22229849cbb57c15e4c1bae02d7e52e672f8c4c))


## v0.49.0 (2024-04-24)

### Bug Fixes

- **rpc/client_utils**: Close clean up policy for BECFigure
  ([`9602085`](https://github.com/bec-project/bec_widgets/commit/9602085f82cbc983f89b5bfe48bf35f08438fa87))

### Features

- **rpc/client_utils**: Timeout for rpc response
  ([`6500a00`](https://github.com/bec-project/bec_widgets/commit/6500a00682a2a7ca535a138bd9496ed8470856a8))


## v0.48.0 (2024-04-24)

### Features

- **cli**: Added auto updates plugin support
  ([`6238693`](https://github.com/bec-project/bec_widgets/commit/6238693ffb44b47a56b969bc4129f2af7a2c04fe))


## v0.47.0 (2024-04-23)

### Features

- **utils/thread_checker**: Util class to check the thread leakage for closeEvent in qt
  ([`71cb80d`](https://github.com/bec-project/bec_widgets/commit/71cb80d544c5f4ef499379a431ce0c17907c7ce8))

### Refactoring

- **utils/container_utils**: Part of the logic regarding locating widgets moved from BECFigure to
  utility class
  ([`77ff796`](https://github.com/bec-project/bec_widgets/commit/77ff7962cc91bce15d1c91b67b75b66fbea612c3))


## v0.46.7 (2024-04-21)

### Bug Fixes

- **plot/image**: Monitors are now validated with current bec session
  ([`67a99a1`](https://github.com/bec-project/bec_widgets/commit/67a99a1a19c261f9a1f09635f274cd9fbfe53639))


## v0.46.6 (2024-04-19)

### Bug Fixes

- **cli**: Fixed support for devices as cli input
  ([`1111610`](https://github.com/bec-project/bec_widgets/commit/1111610f3206c5c46db6b4bd1e8827f1a4cd9e3f))

### Continuous Integration

- Changed ophyd default branch to main
  ([`81484e8`](https://github.com/bec-project/bec_widgets/commit/81484e8160a4a09907313ed747c27ab3b6cbfdc4))


## v0.46.5 (2024-04-19)

### Bug Fixes

- **plots/waveform**: Colormap is correctly passed from BECFigure
  ([`026c079`](https://github.com/bec-project/bec_widgets/commit/026c0792bee25723013fffe57ccff10d9b652913))

- **widgets/figure**: Individual cleanup disabled, making stuck rpc
  ([`ff52100`](https://github.com/bec-project/bec_widgets/commit/ff52100e234debdfb5ccc0869352cfafde52ac93))

### Refactoring

- **examples/jupyter_console_window**: Jupyter console debugging window moved to examples
  ([`b632ed1`](https://github.com/bec-project/bec_widgets/commit/b632ed10956c7feeaa03e04fe5b755965e64da9f))

- **rpc/client_utils**: Update script for grid_scan adds z axis device
  ([`2955b5e`](https://github.com/bec-project/bec_widgets/commit/2955b5ec024dbdeb5a792ba5c7b5519c003959c0))

### Testing

- **rpc/bec_figure**: Test_rpc_plotting_shortcuts_init_configs extended by testing scatter z
  gradient for BECWaveform through RPC
  ([`a156803`](https://github.com/bec-project/bec_widgets/commit/a1568033899bbcdbd457e697d6c8d478df26ba54))


## v0.46.4 (2024-04-16)

### Bug Fixes

- Renaming of bec_client to bec_ipython_client
  ([`4da625e`](https://github.com/bec-project/bec_widgets/commit/4da625e4398bdd937c2b788592f15f7530148292))

- **plots/image**: User can get data as np.ndarray from BECImageItem
  ([`c2c583f`](https://github.com/bec-project/bec_widgets/commit/c2c583fce6f28981990c504dd065705124e40e44))

- **plots/motor_map**: User can get data as dict from BECMotorMap
  ([`c12f2ce`](https://github.com/bec-project/bec_widgets/commit/c12f2cee80b13137a2b70e2d121a079e20d124e2))

- **rpc/server**: Server can accept client or dispatcher
  ([`ecdf0f1`](https://github.com/bec-project/bec_widgets/commit/ecdf0f122b628ee378b80793d498cedafe50fbf8))

### Continuous Integration

- "master" renamed to "main" in semver and pages section
  ([`05e268d`](https://github.com/bec-project/bec_widgets/commit/05e268d4663c58720caf5bf9d3ff310132e9cc32))

- Added workflow .gitlab-ci.yml
  ([`42a9a0c`](https://github.com/bec-project/bec_widgets/commit/42a9a0ca158bbadd6ebe01b88a62cdca47d6f4e8))

- Changed default BEC branch to main
  ([`bd3b1ba`](https://github.com/bec-project/bec_widgets/commit/bd3b1ba0439cd88eb0533d14e645837e84d2e5ed))

- Ci_merge_request_target_branch_name changed to main
  ([`b6feb9a`](https://github.com/bec-project/bec_widgets/commit/b6feb9adb3f4abbf780af8d82d6e3526fb473d32))

- Fixed multi-project pipeline
  ([`22fb5a5`](https://github.com/bec-project/bec_widgets/commit/22fb5a5656618c388d20e9c31f34127f733ca12d))

- Merge AdditionalTests with test stage
  ([`2e3f46e`](https://github.com/bec-project/bec_widgets/commit/2e3f46ea363f8fbd0adc74d32b38ade2a5dcf7c1))

- Pull images via gitlab dependency proxy
  ([`df5234a`](https://github.com/bec-project/bec_widgets/commit/df5234aa52066888f03701d14ac2a67855467a20))

- Set branch name for semver
  ([`4bcae0f`](https://github.com/bec-project/bec_widgets/commit/4bcae0f92110ac7f6588af35c2669064b9faccf6))

- **tests**: Unit tests ci path corrected
  ([`66c0649`](https://github.com/bec-project/bec_widgets/commit/66c0649d7ee1ad5219615efba91cc39c93481ce1))

### Refactoring

- **isort**: Isort applied
  ([`5600624`](https://github.com/bec-project/bec_widgets/commit/5600624c57fc78edbfea45a1c2929909d1044277))

- **plots/image**: All rpc widgets can access `config_dict` as property
  ([`be9847e`](https://github.com/bec-project/bec_widgets/commit/be9847e9d222b12ca4398cae590b4c3456b9e709))

- **plots/image**: Images are accessed as property .images -> returns list[BECImage]
  ([`2f7317b`](https://github.com/bec-project/bec_widgets/commit/2f7317b3288027baeca55e27d5b6cdda485c285a))

### Testing

- Unit tests moved to separate folder; scope of autouse bec_dispatcher fixture reduced only for unit
  tests; ci adjusted
  ([`2446c40`](https://github.com/bec-project/bec_widgets/commit/2446c401d9ec3fff770ec9ba40b604210a5ea0c0))

- **e2e/rpc**: Rpc e2e tests extended
  ([`1bc18a2`](https://github.com/bec-project/bec_widgets/commit/1bc18a201c27277365815f8c654c747d344c50f7))

- **end-2-end**: Rpc end-2-end tests
  ([`4d0df36`](https://github.com/bec-project/bec_widgets/commit/4d0df364d3a6f5738889279c441be09f076a0576))


## v0.46.3 (2024-04-11)

### Bug Fixes

- Producer->connector
  ([`9def373`](https://github.com/bec-project/bec_widgets/commit/9def3734afb361ac2d5cc933661766cdc440e09d))

- **cli/client_utils**: Print_log is buffered; add output processing thread
  ([`285bf01`](https://github.com/bec-project/bec_widgets/commit/285bf0164b6deb91678f03ab2a190680b6d83a02))

- **plots/motor_map**: Removed single callback flag for connecting device_readback motors
  ([`49327a8`](https://github.com/bec-project/bec_widgets/commit/49327a8dbde270c67bc0ce7c757fd4a3eae118b4))

- **test_fake_redis**: Testmessage fixed to pydantic BaseModel
  ([`0b86a00`](https://github.com/bec-project/bec_widgets/commit/0b86a0009d9366b710294a3ab55cb9f4894472c0))

### Refactoring

- **bec_dispatcher**: New BEC dispatcher - rebased
  ([`90907e0`](https://github.com/bec-project/bec_widgets/commit/90907e0a9cf9525705a56cccf0628319dbfd506f))

### Testing

- **utils/bec_dispatcher**: Tests fixed
  ([`301bb91`](https://github.com/bec-project/bec_widgets/commit/301bb916da9716f5d2d515279b5765d3b3722112))


## v0.46.2 (2024-04-10)

### Bug Fixes

- **widget/plots**: Added "get_config" to all children of `BECConnector` to USER_ACCESS
  ([`ee617b7`](https://github.com/bec-project/bec_widgets/commit/ee617b73a2fcad8194394182fcecb0dd4f583a8e))

### Refactoring

- **utils/bec_dispatcher**: New singleton definition
  ([`92cea90`](https://github.com/bec-project/bec_widgets/commit/92cea90971169cca9850bc661ec9574be4a8dee7))


## v0.46.1 (2024-04-10)

### Bug Fixes

- **rpc/client**: Correct name for RPC class BECWaveform (instead of BECWaveform1D)
  ([`cf29035`](https://github.com/bec-project/bec_widgets/commit/cf29035e283e55efa547cbac88e8b622190dfc4d))


## v0.46.0 (2024-04-09)

### Features

- **plot/waveform1d**: Becwaveform1d can show z data of scatter coded to different detector like
  BECMonitor2DScatter; BECWaveform1D name changed to BECWaveform
  ([`3d399ba`](https://github.com/bec-project/bec_widgets/commit/3d399ba1f5d85bc67964febcf8921355f9f1c285))

### Refactoring

- **widget/monitor_scatter_2D**: Deleted
  ([`fe101f9`](https://github.com/bec-project/bec_widgets/commit/fe101f93287a2d47aace7d0f6fe242e1662d9e7f))

### Testing

- Fixed default value for scan id
  ([`6dc1000`](https://github.com/bec-project/bec_widgets/commit/6dc1000de5da0105c581b97802feddc89e9c8db2))

- **plot/figure**: Test extended to check shortcuts for creating subplots
  ([`754d81e`](https://github.com/bec-project/bec_widgets/commit/754d81edf372aa0988ec1e00a7d8a985419cd5cf))


## v0.45.0 (2024-03-26)

### Documentation

- Added api reference; closes #123
  ([`88014d2`](https://github.com/bec-project/bec_widgets/commit/88014d24c1c272a6deea7436a6fa058bdb06fb57))

### Features

- **plots/bec_figure**: Motor Map integrated to BECFigure
  ([`b8519e8`](https://github.com/bec-project/bec_widgets/commit/b8519e8770f8ffc46a1255c18119fc7978ff1d39))

- **plots/bec_motor_map**: Becmotormap build on BECPlotBase
  ([`0f69c34`](https://github.com/bec-project/bec_widgets/commit/0f69c346cd24b7afcd23f444525a170e062b0368))

### Testing

- Mock_client unified for all tests
  ([`ea4d743`](https://github.com/bec-project/bec_widgets/commit/ea4d743a250b1889f8b9241903dfec851e02f0c5))

- **plot/motor_map**: Tests extended
  ([`6e0e69b`](https://github.com/bec-project/bec_widgets/commit/6e0e69b9f7eed7911a7f46aea3957079473c1559))


## v0.44.5 (2024-03-25)

### Bug Fixes

- Circular imports
  ([`c5826f8`](https://github.com/bec-project/bec_widgets/commit/c5826f8887ed44d15d05c8ed0e337080b3146c5a))

### Refactoring

- Isort import formatting
  ([`62f0b15`](https://github.com/bec-project/bec_widgets/commit/62f0b1519385189f1b47022754cc65588a744cf9))

- Renamed scanID to scan_id
  ([`d846266`](https://github.com/bec-project/bec_widgets/commit/d84626633231863b25cc3c57a827f6d6fd78e284))


## v0.44.4 (2024-03-22)

### Bug Fixes

- **cli/server**: Removed BECFigure.start(), the QApplication event loop is started by server.py
  ([`f3a96de`](https://github.com/bec-project/bec_widgets/commit/f3a96dedd7ba49f9a1b713f6a5565f2b3dbb141e))

- **cli/server**: Thread heartbeat replaced with QTimer
  ([`e6b0657`](https://github.com/bec-project/bec_widgets/commit/e6b065767c8605aaef6ed6032ba893d3900b552c))


## v0.44.3 (2024-03-21)

### Bug Fixes

- **cli**: Added gui heartbeat
  ([`882cf55`](https://github.com/bec-project/bec_widgets/commit/882cf55fc5266a2cfb610702e834badff3ad0428))

- **cli**: Don't call user script if gui is not alive
  ([`a92aead`](https://github.com/bec-project/bec_widgets/commit/a92aead7698fa98d6f7f582d030845d0b940ea2d))


## v0.44.2 (2024-03-20)

### Bug Fixes

- **utils/bec_dispatcher**: Bec_dispatcher adjusted to the new BECClient; dropped support to inject
  bec_config.yaml, instead BECClient can be passed as arg
  ([`86416d5`](https://github.com/bec-project/bec_widgets/commit/86416d50cb850b42d312fe17fc46f0b4743dc940))

- **utils/bec_dispatcher**: Try/except to start client, to avoid crash when redis is not running
  ([`9ccd4ea`](https://github.com/bec-project/bec_widgets/commit/9ccd4ea235be4c4332045b7a7f09d6cc6291f7ff))

### Continuous Integration

- Now testing against master branches of bec_lib and ophyd_devices
  ([`1d5442a`](https://github.com/bec-project/bec_widgets/commit/1d5442ac083a494b76b5e3241c49c763af64e04e))


## v0.44.1 (2024-03-19)

### Bug Fixes

- **examples/motor_compilation**: Motor_control_compilations.py do not have any hardcoded config
  anymore
  ([`14f901f`](https://github.com/bec-project/bec_widgets/commit/14f901f1bea2ba7b79903c4743e37384e11533d3))


## v0.44.0 (2024-03-18)

### Bug Fixes

- **cli**: Fixed cleanup procedure
  ([`2d39c5e`](https://github.com/bec-project/bec_widgets/commit/2d39c5e4d18bbb66a5f3340fce7f8944dd4ba19f))

- **cli**: Removed hard-coded signal
  ([`203ae09`](https://github.com/bec-project/bec_widgets/commit/203ae0960688608fb609a742a23e5994bfe9805c))

### Features

- **cli**: Added update script to BECFigure
  ([`9049e0d`](https://github.com/bec-project/bec_widgets/commit/9049e0d27fe9a3860e21ffc3b350eb69e567b71c))


## v0.43.2 (2024-03-18)

### Bug Fixes

- **cli/server**: Added QApplications to enter separate QT event loop ensuring that QT objects are
  not deleted
  ([`d0f9bf1`](https://github.com/bec-project/bec_widgets/commit/d0f9bf17339296a60301e5e6ffe602db369c6c7c))


## v0.43.1 (2024-03-15)

### Bug Fixes

- **plots/image**: Same access pattern for image and image_item for setting up parameters, autorange
  of z scale disabled by default
  ([`b8d4e69`](https://github.com/bec-project/bec_widgets/commit/b8d4e697ac2a5929a1374ce1778046efc3f8187a))

- **widget/various**: Corrected USER_ACCESS methods for children widgets to include inherited
  methods to RPC
  ([`4664661`](https://github.com/bec-project/bec_widgets/commit/4664661cfb4e8bd4a6adb71f2050b25d0b4f3d36))

- **widgets/figure**: Added widgets can be accessed as a list (fig.axes) or as a dictionary
  (fig.widgets)
  ([`fcf918c`](https://github.com/bec-project/bec_widgets/commit/fcf918c48862d069b9fe69cbba7dbecbe7429790))

### Refactoring

- **cli**: Commented debug CLI messages
  ([`32747ba`](https://github.com/bec-project/bec_widgets/commit/32747baa276f23ff842815f8ee2840020c18408d))

- **widget/figure**: Changed add_plot and add_image to specify what should be content of the widget,
  instead of widget id
  ([`d99fd76`](https://github.com/bec-project/bec_widgets/commit/d99fd76c0bb86c7311b3acb2be26e430479d76c9))


## v0.43.0 (2024-03-14)

### Bug Fixes

- **cli**: Find_widget_by_id for BECImageShow changed to be compatible with RPC logic
  ([`4ef6ae9`](https://github.com/bec-project/bec_widgets/commit/4ef6ae90f2afd5e2442465c11ce5165517cd4218))

- **cli**: Fix cli connector.send to set_and_publish for gui_instruction_response
  ([`4076698`](https://github.com/bec-project/bec_widgets/commit/407669853097b40e6fba7d43da001f083140ad74))

- **plots/image**: Access pattern for ImageItems in BECImageShow
  ([`3362fab`](https://github.com/bec-project/bec_widgets/commit/3362fabed7ccd611b35f524c1970aeefbf3a9faf))

- **plots/waveform1d**: Curves_data access disabled
  ([`598479b`](https://github.com/bec-project/bec_widgets/commit/598479bb555a6cd077d5a137052d91314e5af6b7))

### Features

- **plots/image**: Basic image visualisation, getting data are based on stream_connector
  (deprecated)
  ([`9ad0055`](https://github.com/bec-project/bec_widgets/commit/9ad0055336dba50886504a616db6f9f63b23beb3))

- **plots/image**: Change stream processor to QThread with connector.get_last; cleanup method for
  BECFigure to kill all threads if App is closed during acquisition
  ([`7ffedd9`](https://github.com/bec-project/bec_widgets/commit/7ffedd9cebb382fc22f24a6b0b46823db6378d89))

- **plots/image**: Image processor can run in threaded or non-threaded version
  ([`4865b10`](https://github.com/bec-project/bec_widgets/commit/4865b10ced6b321974e7b4b4db12786fe21fd916))

### Refactoring

- **plots/image**: Image logic moved to BECImageItem, image updated from bec_dispatcher with
  register_stream fetching data from dispatcher
  ([`a21bfec`](https://github.com/bec-project/bec_widgets/commit/a21bfec3d9611d6f82a84e23d0d85f1616a2583f))

- **plots/plot_base**: Becplotbase inherits from pg.GraphicalLayout instead of pg.PlotItem, this
  will allow us to add multiple plots into each coordinate of BECFigure.
  ([`70c4e9b`](https://github.com/bec-project/bec_widgets/commit/70c4e9bc5ebba2445480a56d2bf6721840cfd170))


## v0.42.1 (2024-03-10)

### Bug Fixes

- **various**: Repo cleanup, removed - [plot_app, one_plot, scan_plot, scan2d_plot,
  crosshair_example, qtplugins], tests adjusted
  ([`f3b3c2f`](https://github.com/bec-project/bec_widgets/commit/f3b3c2f526d66687b3cc596a5877921953dd0803))


## v0.42.0 (2024-03-07)

### Features

- **utils/bec_dispatcher**: Becdispatcher can register redis stream
  ([`4c0a7bb`](https://github.com/bec-project/bec_widgets/commit/4c0a7bbec7abafc7d04a8aaf10dabd7e668fa908))


## v0.41.4 (2024-03-07)

### Bug Fixes

- **utils/bec_dispatcher**: Becdispatcher can accept new EndpointInfo dataclass.
  ([`c319dac`](https://github.com/bec-project/bec_widgets/commit/c319dacb24e64930af258a81484feeadcb1bc341))

### Continuous Integration

- Drop python/3.9
  ([`8147685`](https://github.com/bec-project/bec_widgets/commit/814768525fda523718a7d54ff3c22085004191af))


## v0.41.3 (2024-03-01)

### Bug Fixes

- **cli/generate_cli**: Added automatic black formatting; added black as a dependency
  ([`d89f596`](https://github.com/bec-project/bec_widgets/commit/d89f596a5d0f0674b1ef3268a9cfee5e32b64ba5))

- **cli/generate_cli**: Typing.get_overloads are only used if the python version is higher than 3.11
  ([`f386563`](https://github.com/bec-project/bec_widgets/commit/f386563aa162eaca9202af16574860bf3eb5a092))

### Testing

- **cli/generate_cli**: Import from future
  ([`110506c`](https://github.com/bec-project/bec_widgets/commit/110506c9a977e6c1b3692d6b0056e0069fd94097))

- **cli/generate_cli**: Test added
  ([`7e0058a`](https://github.com/bec-project/bec_widgets/commit/7e0058a6117941f56c0de359703e673fe3572095))


## v0.41.2 (2024-02-28)

### Bug Fixes

- **utils/bec_dispatcher**: Msg is unp[acked from dict before accessing .content
  ([`bb1f066`](https://github.com/bec-project/bec_widgets/commit/bb1f066c3c5e5076a8906e309030cfb47a6cad12))


## v0.41.1 (2024-02-26)

### Bug Fixes

- **bec_dispatcher**: Adapt code to redis connector refactoring
  ([`8127fc2`](https://github.com/bec-project/bec_widgets/commit/8127fc2960bebd3e862dbe55ac9401af4a6dccb6))

- **bec_dispatcher**: Handle redis connection errors more gracefully
  ([`a2ed2eb`](https://github.com/bec-project/bec_widgets/commit/a2ed2ebe00c623eb183b03f8182ffd672fbf9e1e))


## v0.41.0 (2024-02-26)

### Bug Fixes

- After removing plot from BECFigure, the coordinates are correctly resigned
  ([`d678a85`](https://github.com/bec-project/bec_widgets/commit/d678a85957c13c1fda2b52692c0d3b9b7ff40834))

- Removed DI references, fixed set when adding plot by fig
  ([`7c15d75`](https://github.com/bec-project/bec_widgets/commit/7c15d750117aec9e75111853074630a44dca87ae))

- **cli**: Fixed property access, rebased
  ([`f71dc5c`](https://github.com/bec-project/bec_widgets/commit/f71dc5c5abdd6b8b585cb9b502b11ef513d7813e))

- **cli**: Fixed rpc construction of nested widgets
  ([`da640e8`](https://github.com/bec-project/bec_widgets/commit/da640e888d575b536fdd5d7adbf1df3eda802219))

- **cli/client_utils**: "__rpc__" pop from msg_results
  ([`ebb36f6`](https://github.com/bec-project/bec_widgets/commit/ebb36f62ddc1c5013435f9e7727648b977b6b732))

- **cli/rpc**: Rpc client can return any type of object + config dict of the widgets
  ([`fd711b4`](https://github.com/bec-project/bec_widgets/commit/fd711b475f268fbdb59739da0a428f0355b25bac))

- **cli/rpc**: Server access children widget.find_widget_by_id(gui_id)
  ([`57132a4`](https://github.com/bec-project/bec_widgets/commit/57132a472165c55bf99e1994d09f5fe3586c24da))

- **plots/waveform1d**: Pandas import clean up, export curves with none skipped
  ([`35cd4fd`](https://github.com/bec-project/bec_widgets/commit/35cd4fd6f176ba670fad5d9fec44b305094280d6))

- **rpc**: Added annotations to pass py3.9 tests
  ([`c6bdf0b`](https://github.com/bec-project/bec_widgets/commit/c6bdf0b6a5b12c054863b101a3944efc366686cb))

- **rpc**: Connection to on_rpc_update done through bec_dispatcher
  ([`1c2fb8b`](https://github.com/bec-project/bec_widgets/commit/1c2fb8b972d4cb28cead11989461aea010c4571d))

- **rpc_server**: Fixed gui_id lookup
  ([`4630d78`](https://github.com/bec-project/bec_widgets/commit/4630d78fc28109da7daf53e49dd3cdb9b8084941))

- **tests**: Becdispatcher fixture putted back
  ([`644f103`](https://github.com/bec-project/bec_widgets/commit/644f1031f6ff27064111565b0882cb8b2544aa2f))

- **widget/figure**: Add cleanup method to disconnect all slots before removing Waveform1D from
  layout
  ([`a28b9c8`](https://github.com/bec-project/bec_widgets/commit/a28b9c8981d1058e4dc4146463f16c53413e8db9))

- **widgets/plots**: Added placeholder for cleanup method to BECPlotBase
  ([`24c7737`](https://github.com/bec-project/bec_widgets/commit/24c77376b232c3846a1d6be360ec46acc077b48d))

### Features

- Added @user_access from bec_lib.utils
  ([`b827e9e`](https://github.com/bec-project/bec_widgets/commit/b827e9eaa77f8b64433bb7a54e40ab5ccd86f4b6))

- Becconnector -> mixin class for all BEC Widget to hook them to BEC client
  ([`91447a2`](https://github.com/bec-project/bec_widgets/commit/91447a2d6234de1e8f2bac792e822bfda556abba))

- Becfigure and BECPlotBase created
  ([`9ef331c`](https://github.com/bec-project/bec_widgets/commit/9ef331c272b88f725de9b8497fdf906056c0738b))

- Curve can be modified after adding to the plot
  ([`684592a`](https://github.com/bec-project/bec_widgets/commit/684592ae37e9dd5328a96018c78ca242e10395b2))

- Figure.py create widget factory
  ([`c781b1b`](https://github.com/bec-project/bec_widgets/commit/c781b1b4e4121c4ec6fc8871a4cdf6f494913138))

- Plot can be removed from BECFigure
  ([`60d150a`](https://github.com/bec-project/bec_widgets/commit/60d150a41193aa7659285cf3612965f1a3c57244))

- Rpc decorator to add methods to USER_ACCESS
  ([`b676877`](https://github.com/bec-project/bec_widgets/commit/b6768772424a3ad5ee7e271de19131f8065eef09))

- Start method for BECFigure, jupyter console .ui added to git
  ([`1d26b23`](https://github.com/bec-project/bec_widgets/commit/1d26b2322147d9ea5a6a245e1648c00986f80881))

- Waveform1d.py curves can be removed by identifier by order(int) or by curve_id(str)
  ([`f0ed243`](https://github.com/bec-project/bec_widgets/commit/f0ed243c9197b7d1aab0d99a15e9ba175708ec90))

- Waveform1d.py curves can be stylised; access scan history by index or scanID
  ([`cba3863`](https://github.com/bec-project/bec_widgets/commit/cba3863e5a9ac1187ea643be67db6cfc36b44ee2))

- Waveform1d.py draft
  ([`565e475`](https://github.com/bec-project/bec_widgets/commit/565e475ace72ccc103d71ea98af1dcaf04f37861))

- **cli**: Added cli interface, rebased
  ([`a61bf36`](https://github.com/bec-project/bec_widgets/commit/a61bf36df5d54ad44f78479c2474c4e38e68ed26))

- **utils/entry_validator**: Possibility to validate add_scan_curve with current BEC session
  ([`1db77b9`](https://github.com/bec-project/bec_widgets/commit/1db77b969bcf9b38716ae3d38bf4695b2b8c1f37))

- **widgets/figure**: Clear_all method for BECFigure
  ([`0363fd5`](https://github.com/bec-project/bec_widgets/commit/0363fd5194320a7ea868ef883f8022ea464d0298))

- **widgets/figure.py**: Dark/light theme changer
  ([`08534a4`](https://github.com/bec-project/bec_widgets/commit/08534a4739ec8e85d82a00ab639411dd0198e9d8))

- **widgets/waveform1d**: Data can be exported from rendered curve
  ([`5fc8047`](https://github.com/bec-project/bec_widgets/commit/5fc8047c8ff971cdc2807d02743eae56d288f4d7))

- **widgets/Waveform1D**: Waveform1d can be fully constructed by config
  ([`9a5c86e`](https://github.com/bec-project/bec_widgets/commit/9a5c86ea35178b9cab270fc35e668dd22f3ec8da))

### Refactoring

- Becconnector changed config structure
  ([`4a1792c`](https://github.com/bec-project/bec_widgets/commit/4a1792c20977271b74eed6fba1cd67807c178fbf))

- Becfigure, BECPlotBase changed back to pyqtgraph classes inheritance
  ([`7768e59`](https://github.com/bec-project/bec_widgets/commit/7768e594b529e16c1b69332470747279cd42cc85))

- **plot/Waveform1D,plot/BECCurve**: Beccurve inherits from BECConnector and can refer to parent_id
  (Waveform1D) and has its own gui_id
  ([`99dce07`](https://github.com/bec-project/bec_widgets/commit/99dce077c4ecd5dead2575b247691020a9112cfd))

- **rpc/client**: Changed path to client.py to relative one
  ([`402adc4`](https://github.com/bec-project/bec_widgets/commit/402adc44e86f0e456b6ae673231431a53884408d))

- **widgets/BECCurve**: Set kwargs for curve style while adding curve
  ([`5964778`](https://github.com/bec-project/bec_widgets/commit/5964778a649cdc6dee70922bf118565cc2341290))

### Testing

- **plots/waveform1d**: Tests added
  ([`f06e652`](https://github.com/bec-project/bec_widgets/commit/f06e652b82d3cdcb03da462172d08a123d180c78))

- **test_bec_figure**: Tests for BECFigure added
  ([`f668eb8`](https://github.com/bec-project/bec_widgets/commit/f668eb8b9b2df1cf46e50f3720baa08a53a7b19d))

- **test_plot_base**: Becplotbase tests added
  ([`826a5e9`](https://github.com/bec-project/bec_widgets/commit/826a5e9874c3d87649dc384fc5498aba648a6637))

- **tests/client_mocks**: Added general mock_client with container for fake devices for testing
  ([`4051902`](https://github.com/bec-project/bec_widgets/commit/4051902f09566a3eee5b2c812cbaaae38f113905))

- **tests/test_bec_connector**: Test_bec_connector.py added
  ([`8135f68`](https://github.com/bec-project/bec_widgets/commit/8135f6823013f18d3ee072074e3e3f1c0af58b93))


## v0.40.1 (2024-02-23)

### Bug Fixes

- **utils/bec_dispatcher**: _do_disconnect_slot will shutdown consumer of slots/signals which were
  already disconnected
  ([`feca7a3`](https://github.com/bec-project/bec_widgets/commit/feca7a3dcde6d0befa415db64fc8f9bbf0c06e52))


## v0.40.0 (2024-02-16)

### Features

- **utils.colors**: Golden_angle_color utility can return colors as a list of QColor, RGB or HEC
  ([`5125909`](https://github.com/bec-project/bec_widgets/commit/51259097fa23ff861eac3f7c63624ea591bf1bd3))


## v0.39.0 (2024-02-12)

### Build System

- Added all .ui and .yaml files to pypi install; removed gauss_bpm from default config from
  monitor.py
  ([`968da6f`](https://github.com/bec-project/bec_widgets/commit/968da6f55837b4e2bc52f87d5c0900933828a07d))

### Features

- Active motors from motor_map.py can be changed by slot without changing the whole config
  ([`17f1458`](https://github.com/bec-project/bec_widgets/commit/17f14581d7c4662a2f5814ea477dfae8ef6de555))

- Added full app with all motor movement related widgets into motor_control_compilations.py
  ([`fa4ca93`](https://github.com/bec-project/bec_widgets/commit/fa4ca935bb39fdba4c6500ce9569d47400190e65))

- Comboboxes of motor selection are changed to orange if the motors are not connected yet
  ([`0b9927f`](https://github.com/bec-project/bec_widgets/commit/0b9927fcf5f46410d05187b2e5a83f97a6ca9246))

- Control panels compilations
  ([`8361736`](https://github.com/bec-project/bec_widgets/commit/83617366796ce2926650e38a1a9cec296befd3c6))

- Motor_control.py MotorControl widgets - Absolute + Relative movement, MotorSelection, ErrorMessage
  popups
  ([`6fe08e6`](https://github.com/bec-project/bec_widgets/commit/6fe08e6b8206bcaaa292b7ff0e6b0d32b883f24f))

- Motor_control.py MotorCoordinateTable added basic version to store coordinates and show them in
  motor_map.py
  ([`031cb09`](https://github.com/bec-project/bec_widgets/commit/031cb094e7f8a7be4a295bea99b7ca8e095db8d7))

- Motorcoordinatetable mode_switch added for "Individual" and "Start/Stop" modes
  ([`2f96e10`](https://github.com/bec-project/bec_widgets/commit/2f96e10b9deb76eedd8f6b6e201ba3b0e526a6f0))

### Refactoring

- Base class for motor_control.py widgets
  ([`8139e27`](https://github.com/bec-project/bec_widgets/commit/8139e271de115819e05b7dd03ec6603d50f5482c))

- Motor_control.py clean up
  ([`b52e22d`](https://github.com/bec-project/bec_widgets/commit/b52e22d81f4b0e7d049cb5f834553797b07feae6))

- Motor_control_compilations.py moved to example part of repository
  ([`8afc5f0`](https://github.com/bec-project/bec_widgets/commit/8afc5f0c0c87a61ff7a986e8aff5900f3a3f1973))

- Pylint ignore for tests
  ([`4b0542a`](https://github.com/bec-project/bec_widgets/commit/4b0542a513535117dd18b879f3121b4b6bf0c21e))

### Testing

- Motor_control_compilations.py and motor_control.py tests added
  ([`bf04a4e`](https://github.com/bec-project/bec_widgets/commit/bf04a4e04ab1e3b0e2b2c0895ce052403276533c))


## v0.38.2 (2024-02-07)

### Bug Fixes

- Adapt code to BEC 1.0
  ([`b36131e`](https://github.com/bec-project/bec_widgets/commit/b36131eed5c3a3ea58c0fa4d083e63a3717cdf22))

### Testing

- Fixed import in test_validator_errors.py
  ([`5ebfd2a`](https://github.com/bec-project/bec_widgets/commit/5ebfd2a3c259a64f287e18c41a07df736eca016d))


## v0.38.1 (2024-01-26)

### Bug Fixes

- Monitor.py replots last scan after changing config with new signals; config_dialog.py checks if
  the new config is valid with BEC
  ([`ab275b8`](https://github.com/bec-project/bec_widgets/commit/ab275b8e5f226d6c5d22a844c4c0fae0fdc66108))

### Documentation

- 2d waveform scatter plot changed to 2D scatter plot
  ([`812ffaf`](https://github.com/bec-project/bec_widgets/commit/812ffaf8eafc3f8c3a6973717149e4befba2c395))

- Documentation for example apps and widgets updated
  ([`f7a4967`](https://github.com/bec-project/bec_widgets/commit/f7a496723c3fd113867a712928e06636e3212e1a))

### Refactoring

- Black v24 formatting
  ([`d211b47`](https://github.com/bec-project/bec_widgets/commit/d211b47f4c51f86de129b3fd488690389f8f77f0))


## v0.38.0 (2024-01-23)

### Bug Fixes

- Monitor_scatter_2d.py changed to new BECDispatcher definition
  ([`747e97e`](https://github.com/bec-project/bec_widgets/commit/747e97e0c924cdedb85e9fe7d47512002b791b10))

### Features

- Becmonitor2dscatter for plotting x/y/z signal as a mesh of scatter plot
  ([`75090b8`](https://github.com/bec-project/bec_widgets/commit/75090b857526fa642218986806d0daeb1dec0914))

### Refactoring

- Monitor_scatter_2d.py _init_database replaced with defaultdict
  ([`3c14327`](https://github.com/bec-project/bec_widgets/commit/3c143274c5a0fb9e280d7117115a1456665e057f))

### Testing

- Fix test_bec_monitor_scatter2D.py database init test change to check defaultdict
  ([`8d0083c`](https://github.com/bec-project/bec_widgets/commit/8d0083c4aafd72dcddd9190d5323406d10171e17))

- Test_bec_monitor_scatter2d.py added
  ([`c6fe9d2`](https://github.com/bec-project/bec_widgets/commit/c6fe9d20268204b14bc86c2c4782a380c39c3c5f))


## v0.37.1 (2024-01-23)

### Bug Fixes

- **tests**: Ensure BEC service is shutdown after bec dispatcher test
  ([`4664568`](https://github.com/bec-project/bec_widgets/commit/46645686725a2acb7196dbd1a504c98dbf2e4b5d))

- **tests**: Ensure threads started during plot tests are properly stopped
  ([`3fb6644`](https://github.com/bec-project/bec_widgets/commit/3fb6644543b4065236216b70a583641956a09a60))

### Refactoring

- **tests**: Ensure BEC dispatcher singleton object is renewed at each test
  ([`d909673`](https://github.com/bec-project/bec_widgets/commit/d9096730719997ad02141af25ae9bb9ec3a0e4ee))


## v0.37.0 (2024-01-17)

### Features

- Independent motor_map widget
  ([`1a429b3`](https://github.com/bec-project/bec_widgets/commit/1a429b3024e76446ed530bee71ed797c20843fba))

### Refactoring

- Motor_map.py clean up
  ([`249170e`](https://github.com/bec-project/bec_widgets/commit/249170ea302255922e62d8d93418b8ee3e27a27a))

- Pylint improvement
  ([`8bebc4f`](https://github.com/bec-project/bec_widgets/commit/8bebc4f692056aad69e4bac28c175730565e0f3f))

### Testing

- Test_motor_map.py added
  ([`1cd273c`](https://github.com/bec-project/bec_widgets/commit/1cd273c37542b6581b22fb0ea02c1882c53771e5))


## v0.36.2 (2024-01-17)

### Bug Fixes

- Bec_dispatcher.py can connect multiple topics to one callback slot
  ([`e51be04`](https://github.com/bec-project/bec_widgets/commit/e51be04b95f1a9549a4a3b00d76944aa58b0526a))

- Bec_dispatcher.py can partially disconnect topics from slot
  ([`7607d7a`](https://github.com/bec-project/bec_widgets/commit/7607d7a3b64b3861f4833c9b8f5afc360f31b38d))


## v0.36.1 (2024-01-15)

### Bug Fixes

- Motor_example.py fix to the new .read() structure from bec_lib
  ([`f9c5c82`](https://github.com/bec-project/bec_widgets/commit/f9c5c82381907a19582bf9132740fe27b48d48cc))

### Refactoring

- Motor_example.py get coordinates by .readback.get() method
  ([`bf819bc`](https://github.com/bec-project/bec_widgets/commit/bf819bcf4845c3e7e9f3c3e288a2fb21d20617e1))

- Using motor.readback.read() to access motor coordinates
  ([`6f26e5c`](https://github.com/bec-project/bec_widgets/commit/6f26e5cc3dd0300a5275734d0209a51ef71c4d4f))


## v0.36.0 (2024-01-12)

### Features

- Bec_dispatcher can link multiple endpoints topics for one qt slot
  ([`58721be`](https://github.com/bec-project/bec_widgets/commit/58721bea1a2b4b06220ef0e3b2dcec8c1656213d))


## v0.35.0 (2024-01-12)

### Bug Fixes

- Monitor.py change import of ConfigDialog from relative to absolute in order to make BECPlotter be
  able to open it
  ([`6061b31`](https://github.com/bec-project/bec_widgets/commit/6061b3150e990141eafb8d5b17c7e931c7bf8631))

- Monitor.py clear command from BECPlotter CLI clear now flush database and clear the plots
  ([`ebd4fcc`](https://github.com/bec-project/bec_widgets/commit/ebd4fccda2321aa0dc108a5436fb4cc717911d4b))

- Monitor.py crosshair enabled by default
  ([`97dcc5a`](https://github.com/bec-project/bec_widgets/commit/97dcc5ac768cc4f0122382591238fd5a9d035270))

- Monitor.py fixed not updating config changes after receiving refresh from BECPlotter
  ([`00ef3ae`](https://github.com/bec-project/bec_widgets/commit/00ef3ae9256a368f4842c1dc38a407131181ec1d))

- Monitor.py fixed scan mode
  ([`a706da2`](https://github.com/bec-project/bec_widgets/commit/a706da2490f4cce80e9515633e8437b3667b0db0))

- Monitor_config_validator.py changed to check .describe() instead of signals
  ([`5ab82bc`](https://github.com/bec-project/bec_widgets/commit/5ab82bc13340adb992c921a7211e8e2265861f7a))

- Monitor_config_validator.py valid color is Literal['black','white']
  ([`86c5f25`](https://github.com/bec-project/bec_widgets/commit/86c5f25205dbaa45b7b2efd255f3a3cb2d3eb0b1))

- Motor_config_validation changed to new monitor config structure
  ([`d67bdd2`](https://github.com/bec-project/bec_widgets/commit/d67bdd26167dca6c65627192dbd098af08355d06))

### Continuous Integration

- Fix cobertura for gitlab/16
  ([`9c7a189`](https://github.com/bec-project/bec_widgets/commit/9c7a189bebed9e583304d5f43a93642c10f6958f))

### Features

- Monitor.py access data directly from scan storage
  ([`26c07c3`](https://github.com/bec-project/bec_widgets/commit/26c07c3205debaf88a346410a8ebab0a3ab7a5d9))

- Monitor.py can access custom data send through redis
  ([`6e4775a`](https://github.com/bec-project/bec_widgets/commit/6e4775a1248153f6027be754054f3f43c18514d1))

### Refactoring

- Config_dialog.py refactored to accept new config formatting
  ([`3982c5d`](https://github.com/bec-project/bec_widgets/commit/3982c5d498bf1f8e868091316be66e8ce45022d9))

- Modular_app.py configs changed to new format
  ([`404ca49`](https://github.com/bec-project/bec_widgets/commit/404ca49821514be7d3a6c9e6a009b60222b7e812))

- Monitor.py clean up
  ([`1128ca5`](https://github.com/bec-project/bec_widgets/commit/1128ca5252813228fdc5cf23bd9f133d457e8d24))

- Monitor.py config hierarchy refactor for source (can be 'scan_segment','history', 'redis')
  ([`c995e0d`](https://github.com/bec-project/bec_widgets/commit/c995e0d2350f6a3ab55a4b29cef48f253b648356))

- Monitor.py data for scan segment are only accessed through queue.scan_storage
  ([`c3f2ad4`](https://github.com/bec-project/bec_widgets/commit/c3f2ad45c3a3b54597ab64de4e5105f49ef50a79))

- Monitor.py on_scan_segment old logic separated from on_scan_segment function
  ([`463a60a`](https://github.com/bec-project/bec_widgets/commit/463a60a99c3e77771027b9bd838fe34199235ac9))

- Review response for MR !31
  ([`eb529d2`](https://github.com/bec-project/bec_widgets/commit/eb529d24d2bb1b542fbe12a8bb9cef00fb84814c))

### Testing

- Test_bec_monitor.py fixed
  ([`457567e`](https://github.com/bec-project/bec_widgets/commit/457567ef74fbecfde1b6cea09536eae1ed7b121f))

- Test_validator_errors.py fixed
  ([`90d8069`](https://github.com/bec-project/bec_widgets/commit/90d8069cc3dd35fc5ac867a81688216f45e40ec4))


## v0.34.1 (2023-12-12)

### Bug Fixes

- Formatter and tests fixed
  ([`186c42d`](https://github.com/bec-project/bec_widgets/commit/186c42d6676a495bc2f66d8b7ed37dbf7d0be747))

### Build System

- Fix python requirement
  ([`3ec9caa`](https://github.com/bec-project/bec_widgets/commit/3ec9caae098a001b4c3d52ca6dd1ccf567a6fb4b))

### Continuous Integration

- Added rtd update job
  ([`11281fe`](https://github.com/bec-project/bec_widgets/commit/11281fef533c71b6774400506aed921c9818db1f))

### Documentation

- Gitlab templates for issues and merge requests from main bec repo
  ([`831eddc`](https://github.com/bec-project/bec_widgets/commit/831eddc13600cc06b67de92d39509af37bb05002))

- Readdocs updated
  ([`af995a7`](https://github.com/bec-project/bec_widgets/commit/af995a74f34d59eeaff5d9100117f103ec79765d))

- Readme.md updated
  ([`cba8131`](https://github.com/bec-project/bec_widgets/commit/cba81313671acfee0a40410753c1974008316d07))

### Refactoring

- Replace deprecated imports from typing
  ([`9e852d1`](https://github.com/bec-project/bec_widgets/commit/9e852d1afccdce1a8cea7287c928f233604e4c62))

https://peps.python.org/pep-0585/#implementation

- Repo reorganisation
  ([`f3a47a5`](https://github.com/bec-project/bec_widgets/commit/f3a47a5b080b705620f75035e5c9f052672261d8))

- Repo reorganization
  ([`3abd955`](https://github.com/bec-project/bec_widgets/commit/3abd955465551c1cddc5832e2aa44fbc8870d3bd))


## v0.34.0 (2023-12-08)

### Bug Fixes

- Monitor_config_validator.py - Signal validation changed from field_validator to model_validator to
  check first name and then entry
  ([`0868047`](https://github.com/bec-project/bec_widgets/commit/086804780d19956331d8385381d2f7f9c181e77c))

- Monitor_config_validator.py fix entry validation executed only if name validator is successful
  ([`af71e35`](https://github.com/bec-project/bec_widgets/commit/af71e35e73733472228c4be0061faefaf655b769))

### Features

- Monitor.py error message popup
  ([`a3b24f9`](https://github.com/bec-project/bec_widgets/commit/a3b24f92420420c8968ef4793342c3857c826e57))

### Refactoring

- Monitor.py pylint improvement
  ([`731fba5`](https://github.com/bec-project/bec_widgets/commit/731fba55ec2e0ad3141f429c8e9107a9caab1b1e))

### Testing

- Validation errors tests
  ([`2a33415`](https://github.com/bec-project/bec_widgets/commit/2a334156a8e9c5d10176dfe2aae03cf71b837a71))


## v0.33.0 (2023-12-07)

### Bug Fixes

- Added hooks to react to incoming config messages and instructions
  ([`1084bc0`](https://github.com/bec-project/bec_widgets/commit/1084bc0a803ff73cfa2ab53819bc9809588fa622))

- Fixed default config options
  ([`03bdf98`](https://github.com/bec-project/bec_widgets/commit/03bdf980bcfc37e217cde1beb258d11cee97e0eb))

### Features

- Added axis_width and axis_color as optional plot settings
  ([`504944f`](https://github.com/bec-project/bec_widgets/commit/504944f696a7b2881adec06d29c271fec7e2c981))


## v0.32.2 (2023-12-06)

### Bug Fixes

- Changed exec_ to exec for all apps
  ([`080c258`](https://github.com/bec-project/bec_widgets/commit/080c258d1542aaace093bca74225297b30453f77))

- Yaml_dialog.py changed to use native solution of OS -> should prevent crashing on py3.11
  ([`5adde23`](https://github.com/bec-project/bec_widgets/commit/5adde23a457bbd3ae1488b77d4b927b5bded0473))

### Testing

- Additional tests for error handling for yaml_dialog.py
  ([`f5d1127`](https://github.com/bec-project/bec_widgets/commit/f5d1127d21a53abc2f38f64e0fb10102268baa49))

- Removed captured code for Permission tests
  ([`aad754f`](https://github.com/bec-project/bec_widgets/commit/aad754f4720a4d32f0f5b7d0895ff30f2f4a64f4))


## v0.32.1 (2023-12-06)

### Bug Fixes

- Widget_io print_widget_hierarchy fix comboboxes
  ([`d1f9979`](https://github.com/bec-project/bec_widgets/commit/d1f9979ab1372c2f650c8aff12ccb17d668b52eb))

- Widgetio combobox fixed for qt6 distributions
  ([`4f70097`](https://github.com/bec-project/bec_widgets/commit/4f700976ddd78a6f06e358950786b731ef9051ce))

### Refactoring

- Improve pylint for WidgetIO
  ([`bcc47f3`](https://github.com/bec-project/bec_widgets/commit/bcc47f3740e2e6e70e75e15861a685b7caee5539))


## v0.32.0 (2023-11-30)

### Bug Fixes

- Added missing dependency jedi
  ([`d978740`](https://github.com/bec-project/bec_widgets/commit/d978740f9879580d01e092ad1fead46786d3ed5c))

- Editor.py compact signature on tooltip
  ([`f96cacc`](https://github.com/bec-project/bec_widgets/commit/f96caccfcb43c904887ebfc0b34fd779ffff8bf1))

- Editor.py removed automatic background behind edited text
  ([`d865e2f`](https://github.com/bec-project/bec_widgets/commit/d865e2f1af6eb3d5fb31f9c53088b629a232343f))

- Editor.py switch to disable docstring
  ([`3cc05cd`](https://github.com/bec-project/bec_widgets/commit/3cc05cde147cd520b98f0896beb64781ea47d816))

- Terminal output as QThread
  ([`a0d172e`](https://github.com/bec-project/bec_widgets/commit/a0d172e3dc35bdc2d7e1b43185e31bb9a3629631))

- Toolbar.py automatic initialisation works
  ([`8ad3059`](https://github.com/bec-project/bec_widgets/commit/8ad305959257a58b297896218baae06d09520ee1))

### Build System

- Added option to add PyQt6/PyQt5/PySide2/PySide6 as qt distribution with PyQt6 as default
  ([`b14d95a`](https://github.com/bec-project/bec_widgets/commit/b14d95ad2b608d4c52eb8791f380b2d2c9f11fad))

- Added qtconsole to dependency
  ([`e5010c7`](https://github.com/bec-project/bec_widgets/commit/e5010c77728c37ce8c42d53511a1ae354f06c240))

- Disabled support to PySide2/PySide6, due to no QScintilla support; added pyqtdarktheme
  ([`c174326`](https://github.com/bec-project/bec_widgets/commit/c1743267625c7b368e871e0e2ce0761444d1075e))

### Continuous Integration

- Added libdbus
  ([`65cbd6e`](https://github.com/bec-project/bec_widgets/commit/65cbd6ef287e2adc3f7c1d5642bf9df49d45a262))

- Added libegl1-mesa to the apt-get install command in tests
  ([`bb64088`](https://github.com/bec-project/bec_widgets/commit/bb640882826a65a6edb534df6e121c0731296782))

- Added pylint to ci
  ([`745aa6e`](https://github.com/bec-project/bec_widgets/commit/745aa6e812ae99410a0b37538c0ef58e2fdfe8da))

### Features

- Basic text editor + running terminal output
  ([`9487844`](https://github.com/bec-project/bec_widgets/commit/94878448c8f39a69e9e65df2789da029a9acfc0e))

- Editor.py added splitter between editor and terminal
  ([`c70ddb3`](https://github.com/bec-project/bec_widgets/commit/c70ddb3cb19fecf7ce14b551d7d265e2e0cff357))

- Editor.py basic signature calltip
  ([`045b1ba`](https://github.com/bec-project/bec_widgets/commit/045b1baa60a93d2266800821940d7aa29bd8bbe1))

- Editor.py jedi autocomplete hooked
  ([`fb555b2`](https://github.com/bec-project/bec_widgets/commit/fb555b278a5139f180592280408742d34dc5fa84))

- Jupyter rich console added as alternative to default QTextEdit terminal output
  ([`016b26f`](https://github.com/bec-project/bec_widgets/commit/016b26f5cf05e90da144487a9359ac2a54c8e549))

- Toolbar.py proof-of-concept
  ([`286e62d`](https://github.com/bec-project/bec_widgets/commit/286e62df92927d2efe0b4ab07995f7b5e36a0435))

### Refactoring

- Change from QMainWindow to QWidget
  ([`10dfe9f`](https://github.com/bec-project/bec_widgets/commit/10dfe9fb650bea4939740d87bcb18f0e49e4d491))

- Changed dependency to CAPS
  ([`7d15397`](https://github.com/bec-project/bec_widgets/commit/7d15397ce3f251df77ad0717266da9feb378a6e1))

- Editor.py migration to qtpy
  ([`b07bb3d`](https://github.com/bec-project/bec_widgets/commit/b07bb3dde20e44ba493c9242c31c10f330b4d907))

- Editor.py open/save file refactored to not use native window
  ([`d967faf`](https://github.com/bec-project/bec_widgets/commit/d967fafe3c77249ad24cc01c8cd3288184bf33d5))

- Editor.py signature tooltip process moved to AutoCompleter; simpler logic for signature tooltip
  ([`d7a2c68`](https://github.com/bec-project/bec_widgets/commit/d7a2c6830f47d09b7a4f7f37a5476d08c2a72dfc))

- Improve pylint score
  ([`a4d9713`](https://github.com/bec-project/bec_widgets/commit/a4d9713785d5ba8d60f541260de4be6f5d224480))

- Migration to qtpy
  ([`b6f6bc5`](https://github.com/bec-project/bec_widgets/commit/b6f6bc5b2083ede0f7345996823872a1d603fce1))

- Toolbar.py migration to native qt QToolBar
  ([`ee3b616`](https://github.com/bec-project/bec_widgets/commit/ee3b616ec12939e5035db85b8b19b8eb429c0f7b))

### Testing

- Test_editor.py tests added
  ([`b21c1db`](https://github.com/bec-project/bec_widgets/commit/b21c1db2a9251c78568ba7fe2e968e5973c8acf6))


## v0.31.0 (2023-11-13)

### Documentation

- Pydantic validation module docs
  ([`92a5325`](https://github.com/bec-project/bec_widgets/commit/92a5325aad02fe308caaf9088a3c4386ca055124))

### Features

- Pydantic validation module for monitor.py
  ([`7fec0c7`](https://github.com/bec-project/bec_widgets/commit/7fec0c7e4411c221413d69aeeb4d68ade10d502b))

### Refactoring

- Becmonitor cleanup for validation in on_scan_segment; dropped support for multiple entries for
  single device
  ([`cd9cd9e`](https://github.com/bec-project/bec_widgets/commit/cd9cd9ef9da7f189eabf90deeff21cc0dcc9ebd7))

- Clean up
  ([`6b114c2`](https://github.com/bec-project/bec_widgets/commit/6b114c24611cf7f93aac5bcbe5d914ed76860e3b))

- Configs for BECMonitor are validated by pydantic outside the main widget
  ([`37278e3`](https://github.com/bec-project/bec_widgets/commit/37278e363c701801b774e1533417bca0ea51019f))

- Fix bec_lib imports
  ([`5ec2b08`](https://github.com/bec-project/bec_widgets/commit/5ec2b08e343142b9a449fe25ddb275f4ff8ffaa4))

- Fix bec_lib imports in tests
  ([`cae4f8b`](https://github.com/bec-project/bec_widgets/commit/cae4f8b9342b15562fff93c5d80b37cb38f8af41))

- Monitor.py update_config renamed to on_config_update; gui_id added
  ([`59bc404`](https://github.com/bec-project/bec_widgets/commit/59bc40427cd3bd903bd90268560573ea5e4e0f29))

- Monitor_config_validator.py device_manager renamed to devices
  ([`53494c7`](https://github.com/bec-project/bec_widgets/commit/53494c73271d544edbce222d48161bbb287eefd5))

- Monitor_config_validator.py name validation logic
  ([`84ef7e5`](https://github.com/bec-project/bec_widgets/commit/84ef7e59c9864c9c55dab8e4a1584283c3e7798c))

### Testing

- Tests fixed; test_bec_monitor.py extended for FakeDevice class
  ([`05c8226`](https://github.com/bec-project/bec_widgets/commit/05c822617a9e75ba99113eaa8b9325af4db1fbef))


## v0.30.0 (2023-11-10)

### Bug Fixes

- Added imports to __init__.py in widget for ScanControl class
  ([`b85cc89`](https://github.com/bec-project/bec_widgets/commit/b85cc898d521df1c99a65e579b8fe853bb04cc32))

- Scan_control.py all kwargs are rendered
  ([`4b7592c`](https://github.com/bec-project/bec_widgets/commit/4b7592c2795a26591b3e30870c73aa406316588d))

- Scan_control.py args_size_max fixed
  ([`da9025e`](https://github.com/bec-project/bec_widgets/commit/da9025e032c2bc9b34cf359a20745e3156d2f731))

- Scan_control.py default spinBox limits increases
  ([`5c67026`](https://github.com/bec-project/bec_widgets/commit/5c67026637472d9c77185a59e1bf9a24cfe01307))

- Scan_control.py kwargs and args are added to the correct layouts
  ([`b311069`](https://github.com/bec-project/bec_widgets/commit/b311069722226b95a7902f42815d2c1e219e9584))

- Scan_control.py scan can be executed from GUI
  ([`2e42ba1`](https://github.com/bec-project/bec_widgets/commit/2e42ba174f7abe1590b9afb099dc2d068eb848ae))

- Scan_control.py supports minimum and maximum number of args
  ([`ee2f36f`](https://github.com/bec-project/bec_widgets/commit/ee2f36fb402d626c300a018afacbd57eff14a665))

- Scan_control.py wipe table and reinitialise devices when scan is changed
  ([`5ac3526`](https://github.com/bec-project/bec_widgets/commit/5ac3526384b9ee0eb94568bac035b348eaa52abd))

- Widget_io.py added handler for QCheckBox
  ([`18a7025`](https://github.com/bec-project/bec_widgets/commit/18a702572f6bed41081d368e39c8fc69122c6203))

### Features

- Scan_control.py a general widget which can generate GUI for scan input
  ([`088fa51`](https://github.com/bec-project/bec_widgets/commit/088fa516a8876d112a98cd60aa2a5701dff6b97c))

- Scan_control.py added option to limit scan selection from list of strings as init parameter
  ([`0fe06ad`](https://github.com/bec-project/bec_widgets/commit/0fe06ade5b44d13a9188aef474364b36baa480ef))

- Widgetio support for QLabel
  ([`aa4c7c3`](https://github.com/bec-project/bec_widgets/commit/aa4c7c3385f52e4bbc805ee2aced181929943a89))

### Refactoring

- Changed buttons name to be consistent with other projects
  ([`43777f5`](https://github.com/bec-project/bec_widgets/commit/43777f58f6d16c53e0fb42c543b71f647ba6d038))

- Changed widget_IO.py to widget_io.py for consistency; widget_io.py example excluded from coverage
  ([`975aadb`](https://github.com/bec-project/bec_widgets/commit/975aadbf073eae6eb5617bd6c639daded0b185ce))

- Clean up
  ([`1f01034`](https://github.com/bec-project/bec_widgets/commit/1f0103480d2c8dd4b073eb0321a2f87b61e22da6))

- Scan_control.py clean up
  ([`27f6a89`](https://github.com/bec-project/bec_widgets/commit/27f6a89a290b49eec1517b939d12a2fce1ec40c8))

- Scan_control.py extraction of args separated
  ([`63f23cf`](https://github.com/bec-project/bec_widgets/commit/63f23cf78ef58cace2bc44b3c3897be6ac4ecfb3))

- Scan_control.py generate_input_field refactored into smaller functions
  ([`26c6e1f`](https://github.com/bec-project/bec_widgets/commit/26c6e1f4b8f14f91c5d78f8c527bb7e673160bae))

- Scan_control.py kwargs and args layouts changed to QGridLayouts
  ([`f5ff15f`](https://github.com/bec-project/bec_widgets/commit/f5ff15fb9a2508e35ddb8b7ad21f684b10e806f5))

- Scan_control.py kwargs are in grid layout, args in table widget
  ([`8bc88ca`](https://github.com/bec-project/bec_widgets/commit/8bc88ca195695c4428f7f219d42bf0ed547f62a0))

- Scan_control.py refactor to use WidgetIO
  ([`3be9c97`](https://github.com/bec-project/bec_widgets/commit/3be9c974b50eb1dbee4a2a21e218364832e90ab7))

- Widget_hierarchy.py changed into general purpose modul to extract values from widgets using
  handlers
  ([`9308f60`](https://github.com/bec-project/bec_widgets/commit/9308f60b889a403bfc6973f4bc359620dadb2c6a))

- Widget_hierarchy.py renamed to widgets_io.py
  ([`3c28cf0`](https://github.com/bec-project/bec_widgets/commit/3c28cf0e0180a338eb326f3170852f479d1389c2))

### Testing

- Test_widget_io.py fixed
  ([`679d3e1`](https://github.com/bec-project/bec_widgets/commit/679d3e198085daa4bef451a06f9bd6f6854559cf))

- Tests for scan_control
  ([`832a438`](https://github.com/bec-project/bec_widgets/commit/832a438b24bbb6be6f0d5e6e14a51a0d4e8c65b4))


## v0.29.0 (2023-10-31)

### Bug Fixes

- Config_dialog.py can load the current configuration of the plot
  ([`f94a29b`](https://github.com/bec-project/bec_widgets/commit/f94a29bf4be0a883abc200821746c3d81a0c00d4))

- Config_dialog.py config from default mode can be exported to dict
  ([`55b5ca7`](https://github.com/bec-project/bec_widgets/commit/55b5ca7381dc33119baac0f48c76fc9d9e8215ae))

- Config_dialog.py export to .yaml fixed
  ([`7e99920`](https://github.com/bec-project/bec_widgets/commit/7e99920fc565acd59cb3a4286ac5ee40597d8af4))

- Config_dialog.py prevents to add one scan twice
  ([`12469c8`](https://github.com/bec-project/bec_widgets/commit/12469c8c1e45f83cc0c65708bd412103a8ec1838))

- Config_dialog.py scan_type structure implemented
  ([`e41d81c`](https://github.com/bec-project/bec_widgets/commit/e41d81cbd9371f8633c1e7de82c8f9b64fcb721b))

- Config_dialog.py tabs for scans and plots are closable now
  ([`ec88564`](https://github.com/bec-project/bec_widgets/commit/ec88564e6577cd6579c30f36193c4a0e5fcbc483))

- Device_monitor.py BECDeviceMonitor can be promoted in the QtDesigner and then setup in the modular
  app
  ([`afab283`](https://github.com/bec-project/bec_widgets/commit/afab283988a1acc008bc53ae5a56a8f67504da81))

- Device_monitor.py crosshairs can be attached again
  ([`644a97a`](https://github.com/bec-project/bec_widgets/commit/644a97aee848c973125375d5f28d3edf2ffc20cf))

- Modular_app.py configs are linked to the actual version of the state of the device monitor
  ([`d78940d`](https://github.com/bec-project/bec_widgets/commit/d78940da3f114062aa397b87c169f26cbc131a5f))

- Test_bec_monitor.py config loaded fresh in the test function to avoid parameter leak
  ([`3866d7c`](https://github.com/bec-project/bec_widgets/commit/3866d7ce4de3391fe57ef872808f7620562eeeb0))

- Test_bec_monitor.py QApplication instance removed
  ([`77e1d09`](https://github.com/bec-project/bec_widgets/commit/77e1d0925db2dc6669159fbe3fb08daf330cb5c8))

- Test_bec_monitor.py setup_monitor help function changed to pytest.fixture
  ([`989cd51`](https://github.com/bec-project/bec_widgets/commit/989cd51162147805db1229b50b330af29f275204))

- Test_config_dialog.py - QApplication removed
  ([`1cdd760`](https://github.com/bec-project/bec_widgets/commit/1cdd760e4062de1f19837737766ce05edc9ac2da))

- Test_config_dialog.py - test_add_new_plot_and_modify qtbot action .click() changed -> function
  called directly
  ([`1333e6c`](https://github.com/bec-project/bec_widgets/commit/1333e6cbca18943b0a61206dc1ba63720b031b40))

- Test_config_dialog.py disabled
  ([`4e710dd`](https://github.com/bec-project/bec_widgets/commit/4e710dda5e88b2e82ec87db350e8b1fe6aa09181))

- Test_config_dialog.py QApplication instance added
  ([`60e864b`](https://github.com/bec-project/bec_widgets/commit/60e864b2590d121e1b0ad645d39d1a028abe8d7b))

- Wrong __init__.py in modular_app
  ([`d52aa15`](https://github.com/bec-project/bec_widgets/commit/d52aa15aac42f09487c828836e377c78596037bd))

- Yaml_dialog.py added return None if no file path is specified
  ([`ff1d918`](https://github.com/bec-project/bec_widgets/commit/ff1d918d43f0f2e5fe8d78c6de9051c50e0e12c1))

- Yaml_dialog.py added support for .yml files
  ([`10539f0`](https://github.com/bec-project/bec_widgets/commit/10539f0ba59be716102b2c0577ea62f5c4a3136a))

### Documentation

- Added sphinx base structure
  ([`9d36b96`](https://github.com/bec-project/bec_widgets/commit/9d36b9686e31b2c4b4206ad47b385c8f2769c641))

- Config_dialog.py comments added to example cases
  ([`4a6e73f`](https://github.com/bec-project/bec_widgets/commit/4a6e73f4f791d2152ff29680a4e28529a8df0b47))

- Device_monitor.py update docstrings
  ([`a785bca`](https://github.com/bec-project/bec_widgets/commit/a785bca8806613f9e1e4b67380e72867b581fe6e))

### Features

- Config_dialog.py interactive editor of plot settings
  ([`c9e5dd5`](https://github.com/bec-project/bec_widgets/commit/c9e5dd542c9eb7c9069d1c0f1256a634a166eb40))

- Modular_app.py, device_monitor.py, config_dialog.py linked together, plot configuration can be
  done through GUI
  ([`bf2a09e`](https://github.com/bec-project/bec_widgets/commit/bf2a09e6307da63ecf02a1286095a19e5f1dcab4))

- Qt_utils custom class for class where one can delete the row with backspace or delete
  ([`a6616f5`](https://github.com/bec-project/bec_widgets/commit/a6616f5986d59ad8d065105234f5b704731cce71))

- Widget_hierarchy.py tool to inspect hierarchy of the widget
  ([`cda8dae`](https://github.com/bec-project/bec_widgets/commit/cda8daeb35b36692316173a19fb29f1cc0dbdb7c))

- Yaml_dialog.py interactive QFileDialog window to load/save .yaml files to/from dict
  ([`2b29b6c`](https://github.com/bec-project/bec_widgets/commit/2b29b6cfe2ea94a974da4a332c47473176ddddff))

### Refactoring

- Becdevicemonitor changed to BECMonitor
  ([`cb6fb9d`](https://github.com/bec-project/bec_widgets/commit/cb6fb9d78b9c7dba2289adb64ed081098fe1ebdc))

- Config_dialog.py add_new_plot_tab and add_new_scan_tab changed names
  ([`fd49f1b`](https://github.com/bec-project/bec_widgets/commit/fd49f1b484c190cf1dc5f7d0e74ce78371d0f3f3))

- Config_dialog.py clean up
  ([`93db0c2`](https://github.com/bec-project/bec_widgets/commit/93db0c21efe9d7170a82af2cb0621caa3cd6cb09))

- Config_dialog.py hook_plot_tab_signals refactored
  ([`fbb7a91`](https://github.com/bec-project/bec_widgets/commit/fbb7a918cc4b31f8e3d810970c3979cc718616fa))

- Config_dialog.py load dict without scan mode
  ([`7d5429a`](https://github.com/bec-project/bec_widgets/commit/7d5429a162df6e5096200250ee232761de618a6b))

- Config_dialog.py simpler add_new_scan and add_new_plot
  ([`8ffb7d8`](https://github.com/bec-project/bec_widgets/commit/8ffb7d8961476239a1cf6eedd2e5f3937662b636))

- Dialogconfig implemented directly to the BECDeviceMonitor
  ([`f1d7abe`](https://github.com/bec-project/bec_widgets/commit/f1d7abeb25392e62524fc08fd335b4fa73688b30))

- Qt_utils/hierarchy function refactored to use widget handler allowing to add more widget support
  in the future
  ([`de23c28`](https://github.com/bec-project/bec_widgets/commit/de23c28e40ddf034c6be58ba13b3dba3203b60b4))

- Test configs are saved as yaml and shared for similar tests
  ([`5ad19b4`](https://github.com/bec-project/bec_widgets/commit/5ad19b4d7b76c1424ae105c711c4e08a2225d2a9))

- Test_bec_monitor.py and test_config_dialog.py cleaned up
  ([`3a4cbb1`](https://github.com/bec-project/bec_widgets/commit/3a4cbb1bb684539e7457f04ee36349181d149231))

- Test_bec_monitor.py widget name changed
  ([`a3a72b9`](https://github.com/bec-project/bec_widgets/commit/a3a72b9b935e7d703be382e47c68db46bd4468c3))

- Test_config_dialog.py and test_bec_monitor.py clean up
  ([`1fd0185`](https://github.com/bec-project/bec_widgets/commit/1fd018512fb0fd5901c0cefab1e9e1353b508755))

- Yaml_dialog.py save/load logic changed
  ([`42fe859`](https://github.com/bec-project/bec_widgets/commit/42fe859fca80cc6f08a02d3cda2c4cb2ccec9329))

### Testing

- Becdevicemonitor tests
  ([`e4336cc`](https://github.com/bec-project/bec_widgets/commit/e4336cca30d7f9bef400fe1eed0d6b20c8ae9bfa))

- Test_config_dialog.py added
  ([`6a5e0ad`](https://github.com/bec-project/bec_widgets/commit/6a5e0adfb29b4caf5e6b5c15869390370c623af5))

- Test_hierarchy.py added
  ([`f396f98`](https://github.com/bec-project/bec_widgets/commit/f396f98e7327ffd8bdadd3ab03cb3da9a95ab967))

- Test_yaml_dialog.py tests for loading/saving dialog for .yaml export
  ([`850f023`](https://github.com/bec-project/bec_widgets/commit/850f02338e4dc7fe587bad0faa85a69faa0a9abb))


## v0.28.1 (2023-10-19)

### Bug Fixes

- Stream_plot.py on_dap_update data dict opened correctly
  ([`28908dd`](https://github.com/bec-project/bec_widgets/commit/28908dd07c1eef8a9d3213a581393e665b310d1b))

### Refactoring

- Bec_dispatcher.py changed to Ivan's version
  ([`6d6b1e9`](https://github.com/bec-project/bec_widgets/commit/6d6b1e9155096f60f8d6c5f02fe8491cd69fa653))

- Duplicate scripts of BasicPlot removed, BasicPlot renamed to StreamPlot
  ([`144e56c`](https://github.com/bec-project/bec_widgets/commit/144e56cdd91fccb29acfebb6f61d08a6c5a7f412))

- Placeholders for stream plot
  ([`f022153`](https://github.com/bec-project/bec_widgets/commit/f022153fa26a7c8b2682505f1a21a0d0295044c1))

- Stream_plot.py changed client initialization
  ([`17ea7ab`](https://github.com/bec-project/bec_widgets/commit/17ea7ab703b1b22b4d0c3c5fb30bd28a57b2c807))

- Stream_plot.py color static methods removed
  ([`ad2b798`](https://github.com/bec-project/bec_widgets/commit/ad2b798f116a191f6bc15fdd5111ab61ee1aeb7a))

### Testing

- Add bec_dispatcher tests
  ([`7152c5b`](https://github.com/bec-project/bec_widgets/commit/7152c5b229cb7fb5bfd8d4e7697f668a867c602c))

- Test_basic_plot.py deactivated due to non-existing method on_scan_segment
  ([`8f83115`](https://github.com/bec-project/bec_widgets/commit/8f83115efc2ef53ef1f0ff3ece5a5987b08920ae))

- Test_stream_plot.py basic tests for stream_plot.py, test_basic_plot.py removed
  ([`2925a5f`](https://github.com/bec-project/bec_widgets/commit/2925a5f20ef3b0dc6d66f2d9781775f53c01dbfc))


## v0.28.0 (2023-10-13)

### Bug Fixes

- Scan_mode for BECDeviceMonitor fixed init_ui
  ([`59bba14`](https://github.com/bec-project/bec_widgets/commit/59bba1429c1f8aeeb562b539583e71303506bd58))

### Features

- Becdevicemonitor modular class which can be used to replace placeholder in .ui file.
  ([`f3f55a7`](https://github.com/bec-project/bec_widgets/commit/f3f55a7ee0ad58aab74526a24f27436fd2bef61d))

- Placeholders initialised
  ([`75af040`](https://github.com/bec-project/bec_widgets/commit/75af0404b3aa5f454528255e8971af07c4e8b39b))


## v0.27.2 (2023-10-12)

### Bug Fixes

- Scan_plot tests
  ([`f7cbdbc`](https://github.com/bec-project/bec_widgets/commit/f7cbdbc5ca318d60a9501df3fa03c7dea15b5b21))

Add scanID key to scan_segment in tests

### Refactoring

- Emit content and metadata from messages in connect_slot
  ([`78b666f`](https://github.com/bec-project/bec_widgets/commit/78b666ffdb89ddf160a2e9ad91c8577e64884f6a))

- Remove all custom topic connection methods
  ([`f01078f`](https://github.com/bec-project/bec_widgets/commit/f01078fc2165f236ae07539fd1d5d05f25712235))

- Replace connect with connect_slot
  ([`7335aa9`](https://github.com/bec-project/bec_widgets/commit/7335aa9597a519371c3f02f21ea89edb06333eaf))

- Switch to generic connect_slot method in plots
  ([`616de26`](https://github.com/bec-project/bec_widgets/commit/616de26150f473342fbac4f2db80e9acca035a1b))


## v0.27.1 (2023-10-10)

### Bug Fixes

- Extreme.py advanced error handling with possibility to reload different config
  ([`d623cf9`](https://github.com/bec-project/bec_widgets/commit/d623cf95391adfc89837cd54ca1b2a1b6e491a3c))

- Extreme.py advanced error handling with possibility to reload different config
  ([`51c3a9e`](https://github.com/bec-project/bec_widgets/commit/51c3a9e9ee3d75c8324300afac366dcdb9adb876))

- Extreme.py client and device manager initialisation
  ([`cf15163`](https://github.com/bec-project/bec_widgets/commit/cf15163bd91291e9851662c147b2e799ae022b9e))

- Extreme.py client and device manager initialisation
  ([`ae79faa`](https://github.com/bec-project/bec_widgets/commit/ae79faa7ed8e9d8f680e1be1afefe43706305d9a))

- Extreme.py default config file changed to the config_example.yaml
  ([`d356cf7`](https://github.com/bec-project/bec_widgets/commit/d356cf734b81fd7ed2c9b48ee85a1722af179d83))

- Extreme.py default config file changed to the config_example.yaml
  ([`5814113`](https://github.com/bec-project/bec_widgets/commit/5814113f73fb1c4552bb715b27d3330decd9c878))

- Extreme.py error in configuration are displayed as messagebox
  ([`89a52a0`](https://github.com/bec-project/bec_widgets/commit/89a52a0948ee300e57bb7198eac339ee771bff06))

- Extreme.py error in configuration are displayed as messagebox
  ([`9750039`](https://github.com/bec-project/bec_widgets/commit/9750039097c9e4b9a45603dcefe76e5b2e8920fd))

- Extreme.py improved error handling for scan types mode
  ([`ece1859`](https://github.com/bec-project/bec_widgets/commit/ece1859a63b83b1d56b33cc610efea6876dd9e1f))

- Extreme.py improved error handling for scan types mode
  ([`fbd299c`](https://github.com/bec-project/bec_widgets/commit/fbd299c7e7cf548886e2b1787d8e188c708ee8cd))

- Extreme.py init_plot_background error handling
  ([`dafb6fa`](https://github.com/bec-project/bec_widgets/commit/dafb6fae7a526d5b311ded1d0424ac4dbb3c8b74))

- Extreme.py init_plot_background error handling
  ([`c525eba`](https://github.com/bec-project/bec_widgets/commit/c525eba88576e0094063019d00fba6a43c52b42e))

- Extreme.py init_ui changed > to >= for setting number of columns
  ([`a0a89fe`](https://github.com/bec-project/bec_widgets/commit/a0a89fe704db6c11a99a26a080051af1c677ba7a))

- Extreme.py init_ui changed > to >= for setting number of columns
  ([`6c773c7`](https://github.com/bec-project/bec_widgets/commit/6c773c7c94e5eee700b74a792657978be86dbbf4))

- Extreme.py retry action fixed in ErrorHandler
  ([`b76df1b`](https://github.com/bec-project/bec_widgets/commit/b76df1b583a5922229f97876f9e65e0cad64c88e))

- Extreme.py retry action fixed in ErrorHandler
  ([`5162270`](https://github.com/bec-project/bec_widgets/commit/5162270d28ca8eab4eac9d9665e2fb4c5e8a33a3))

- Extreme.py ui is initialised for the first scan of config in scan mode
  ([`82bebe6`](https://github.com/bec-project/bec_widgets/commit/82bebe6b41004befcb1b54db141e20ff844f76e5))

- Extreme.py ui is initialised for the first scan of config in scan mode
  ([`fc60984`](https://github.com/bec-project/bec_widgets/commit/fc6098414e328e14ec9ab6006538f46e36f17723))

- Extreme.py validation function to check config key component structure
  ([`5a7ac86`](https://github.com/bec-project/bec_widgets/commit/5a7ac860a8cf5cef53ae699b2869e649c1721f9d))

- Extreme.py validation function to check config key component structure
  ([`824ce82`](https://github.com/bec-project/bec_widgets/commit/824ce821cd5f060f2c550b970afb1f3479a006ef))

- Formatter fixed
  ([`153c5f4`](https://github.com/bec-project/bec_widgets/commit/153c5f4f9d168f433380bd2deddd2b17a45916a3))

### Refactoring

- Added __init__.py to all example folders
  ([`4772c24`](https://github.com/bec-project/bec_widgets/commit/4772c244c2c98230115c387a04f0d5d6943aa7b3))

- Added __init__.py to all example folders
  ([`f74a6a0`](https://github.com/bec-project/bec_widgets/commit/f74a6a0b8bbac0bc665cb51d8ababaf195162126))

- Extreme.py error messages for config file moved to ErrorHandler class
  ([`8050bdf`](https://github.com/bec-project/bec_widgets/commit/8050bdf82d8a76257c834105e13b72fdb6193792))

- Extreme.py error messages for config file moved to ErrorHandler class
  ([`d2c12a9`](https://github.com/bec-project/bec_widgets/commit/d2c12a9f1cd31489666bf9264e90e73bcf6435da))

- Extreme.py ErrorHandler fixed, new configs are correctly loaded
  ([`aed65b4`](https://github.com/bec-project/bec_widgets/commit/aed65b411a68d64c8206c61db0a95c0e36ac1e90))

- Extreme.py ErrorHandler fixed, new configs are correctly loaded
  ([`5637c93`](https://github.com/bec-project/bec_widgets/commit/5637c938cfb75b75d98304f4c041f82c21d603cd))

- Fixed formatting for mca plot
  ([`977ce3a`](https://github.com/bec-project/bec_widgets/commit/977ce3ae93c65560820aedfc2083cc243b9b5ae1))

- Test_extreme.py corrected typos
  ([`9e7224e`](https://github.com/bec-project/bec_widgets/commit/9e7224e0ae283ca1bc668f27bbf1d43f0104e97f))

- Test_extreme.py corrected typos
  ([`eb1f1d4`](https://github.com/bec-project/bec_widgets/commit/eb1f1d481e21fd9c174d893a4fe2d65347719f3c))

### Testing

- Added initial tests for extreme.py
  ([`80190cc`](https://github.com/bec-project/bec_widgets/commit/80190ccba782325e0b9b4f3c67d3aff2e5004663))

- Added initial tests for extreme.py
  ([`779f34f`](https://github.com/bec-project/bec_widgets/commit/779f34f5006aabd7d701699b6f8490bcbe875182))

- Added test_on_image_update for eiger_plot.py
  ([`ad1d69f`](https://github.com/bec-project/bec_widgets/commit/ad1d69fa662dbdb29ead4731ae205f5adc493c6a))

- Added test_on_image_update for eiger_plot.py
  ([`70684d1`](https://github.com/bec-project/bec_widgets/commit/70684d119f1e8ee7d0d69df0e3587ab8aac15ad3))

- Added test_start_zmq_consumer for eiger_plot.py
  ([`7485aa9`](https://github.com/bec-project/bec_widgets/commit/7485aa999f0c5b255f9279bb8d73fa9d10246560))

- Added test_start_zmq_consumer for eiger_plot.py
  ([`0a0d51d`](https://github.com/bec-project/bec_widgets/commit/0a0d51d278679fc5eca234293b70c91759cbdbbe))

- Added test_zmq_consumer for eiger_plot.py
  ([`abd3ebe`](https://github.com/bec-project/bec_widgets/commit/abd3ebec1fdddb54247a45544e4f5eb9046716e4))

- Added test_zmq_consumer for eiger_plot.py
  ([`c827a25`](https://github.com/bec-project/bec_widgets/commit/c827a25dab5f31f330128bdc4e944f568537d51b))

- Test_eiger_plot.py added qtbot.waitExposed(widget)
  ([`8b3a0ba`](https://github.com/bec-project/bec_widgets/commit/8b3a0baaa60b9f98550e6ddcd2b8ed7435f76dc0))

- Test_eiger_plot.py added qtbot.waitExposed(widget)
  ([`6322c47`](https://github.com/bec-project/bec_widgets/commit/6322c4720f67ef38d35ee1a9c5811348e8cd672e))

- Test_eiger_plot.py optimised imports
  ([`5e9deae`](https://github.com/bec-project/bec_widgets/commit/5e9deae7651053de6d939f79eb6220fb139cc8ac))

- Test_eiger_plot.py optimised imports
  ([`08d9569`](https://github.com/bec-project/bec_widgets/commit/08d956940e744987176556c728560ecf5dce1ffb))

- Test_extreme.py error handling tested
  ([`fc31960`](https://github.com/bec-project/bec_widgets/commit/fc31960c618323332ef38474b79b379f16432f87))

- Test_extreme.py error handling tested
  ([`90f22c2`](https://github.com/bec-project/bec_widgets/commit/90f22c2288ef3e9f9430a4c0dc80030c0a514ba1))

- Test_extreme.py ErrorHandler tested separately
  ([`835bda0`](https://github.com/bec-project/bec_widgets/commit/835bda0a539cef18bf626a8b3307a050bd1f9232))

- Test_extreme.py ErrorHandler tested separately
  ([`ac2a41d`](https://github.com/bec-project/bec_widgets/commit/ac2a41d2d859de16ce322fad0356b97203330d96))

- Test_extreme.py init_ui more edge cases
  ([`7b3a873`](https://github.com/bec-project/bec_widgets/commit/7b3a87380056fef260d92a5487e4a6eb29338647))

- Test_extreme.py init_ui more edge cases
  ([`36942b3`](https://github.com/bec-project/bec_widgets/commit/36942b316a8162e905c6679f014dcb5238c7f84a))

- Test_extreme.py MessageBox buttons Cancel and Retry tested
  ([`2faeb63`](https://github.com/bec-project/bec_widgets/commit/2faeb639be4ae44d982a78539468419114c8b9ef))

- Test_extreme.py MessageBox buttons Cancel and Retry tested
  ([`6c3dfdd`](https://github.com/bec-project/bec_widgets/commit/6c3dfddd2823b22b5bfd64f833934a8ebd731d24))

- Test_extreme.py on_scan_segment tested with all entries correctly defined
  ([`126451a`](https://github.com/bec-project/bec_widgets/commit/126451a7a98bde9433eb2d907988d69b6fe25a67))

- Test_extreme.py on_scan_segment tested with all entries correctly defined
  ([`0ec65a0`](https://github.com/bec-project/bec_widgets/commit/0ec65a0b4109b50a9bbc2d7a9501610031492596))

- Test_extreme.py test_init_config fixed for scan_config
  ([`69aaea2`](https://github.com/bec-project/bec_widgets/commit/69aaea24f93fd4ede22a37649fbd84a5012a0594))

- Test_extreme.py test_init_config fixed for scan_config
  ([`0338462`](https://github.com/bec-project/bec_widgets/commit/0338462a85c55683bfc09f6531af5a6137449517))

- Test_extreme.py test_init_config new config tested
  ([`f8d30c9`](https://github.com/bec-project/bec_widgets/commit/f8d30c9b0e563e19b32efff417d20ee802edc600))

- Test_extreme.py test_init_config new config tested
  ([`daf4ee1`](https://github.com/bec-project/bec_widgets/commit/daf4ee190e659bc9a7146631d01560d8f3b7e81f))


## v0.27.0 (2023-09-25)

### Bug Fixes

- Epics removed from requirements
  ([`44cc881`](https://github.com/bec-project/bec_widgets/commit/44cc881ac9e69c68f1f5296fea62a14daa55d4e3))

- Extreme.py formatting fixed
  ([`63f52fc`](https://github.com/bec-project/bec_widgets/commit/63f52fc8419cd53856a32af6be3f548f8e077cd1))

- Line_plot.py ROI interactions fixed
  ([`e4f23f5`](https://github.com/bec-project/bec_widgets/commit/e4f23f51012b54cde5cd41bb9ab356a277ef4b2f))

- Motor_example.py - new more robust logic for getting coordinates for table go buttons
  ([`08f508f`](https://github.com/bec-project/bec_widgets/commit/08f508f4c3c3e1f3c2d4c6dda0d8e6693e9331b5))

- Motor_example.py duplicate table fixed
  ([`401fec8`](https://github.com/bec-project/bec_widgets/commit/401fec85395886ea2816b6993bf8084b6e652967))

- Motor_example.py export .csv logic fixed
  ([`85841cd`](https://github.com/bec-project/bec_widgets/commit/85841cdf1fc44472cfcc7e3e6529a41018140896))

- Motor_example.py load .csv logic fixed
  ([`b78152b`](https://github.com/bec-project/bec_widgets/commit/b78152b14999ba5c07d7cd2ef2e3309df1ba5ca6))

- Motor_example.py manual changing coordinates in start/stop works again
  ([`b13509e`](https://github.com/bec-project/bec_widgets/commit/b13509e9eb88b55a59b141b0cec06f3c8a983151))

- Motor_example.py new independent mapping relying on the table
  ([`673ed32`](https://github.com/bec-project/bec_widgets/commit/673ed325d1f56505035899549ea555497823a31f))

- Motor_example.py precision in duplicate table fixed
  ([`05f48de`](https://github.com/bec-project/bec_widgets/commit/05f48de3f1f6793de3f6a8bc2c5e3ad3261dfcf0))

- Motor_example.py replot points logic simplified
  ([`a15860a`](https://github.com/bec-project/bec_widgets/commit/a15860abac984328382868b0a953960c44792c41))

- Motor_example.py user is blocked to duplicate last entry in start/end mode if end coordinate was
  not defined
  ([`418480f`](https://github.com/bec-project/bec_widgets/commit/418480f1fcdc72c05887e8b73c24f76e1e8475b2))

- Online changes e21543
  ([`b41d63e`](https://github.com/bec-project/bec_widgets/commit/b41d63ea4d6e15c80a7baab7a70c607079152d0a))

### Features

- Motor_example.py in start/end mode new button allowing user to go to end position
  ([`65b045e`](https://github.com/bec-project/bec_widgets/commit/65b045e1a26a0f799311e9dca25e2a9dfd7f7147))

### Performance Improvements

- Motor_example.py replot logic optimizes
  ([`a4fb6bd`](https://github.com/bec-project/bec_widgets/commit/a4fb6bd1d2c819740077cdc7291daf28a9e4abdd))

### Refactoring

- Motor_example.py - function to connect buttons in the table
  ([`6124eab`](https://github.com/bec-project/bec_widgets/commit/6124eab971d04ba0f214d9cdcff688d7aceed661))

- Motor_example.py removed old table related functions
  ([`ed3f656`](https://github.com/bec-project/bec_widgets/commit/ed3f656d5e018463761e336981d3b6fdfa8283d2))


## v0.26.7 (2023-09-19)

### Bug Fixes

- Eiger_plot_hist.py removed
  ([`abe35bf`](https://github.com/bec-project/bec_widgets/commit/abe35bf96757a38395733bddbd8702a29fd26f42))


## v0.26.6 (2023-09-19)

### Bug Fixes

- Extreme.py fixed logic of loading new config.yaml during app operation
  ([`4287ac8`](https://github.com/bec-project/bec_widgets/commit/4287ac888591abf27a4e4ce8c23f94d54bc6c2a9))

- Extreme.py saved to .yaml works correctly for different scans configurations
  ([`cb144c7`](https://github.com/bec-project/bec_widgets/commit/cb144c7c2cba50fc49ba53b0a9e3293b549665be))

### Documentation

- Extreme.py updated documentation
  ([`7ff72b4`](https://github.com/bec-project/bec_widgets/commit/7ff72b4086e5e340d591d130f011f83fc8370315))

### Refactoring

- Extreme.py changed initialisation of config
  ([`a694023`](https://github.com/bec-project/bec_widgets/commit/a6940235be0dbe6ee0ee8f74a07c75df08c8d061))

- Extreme.py plot init moved to config_init
  ([`5f3d55b`](https://github.com/bec-project/bec_widgets/commit/5f3d55b760ed69a57afbfa8bb1d7eb8db0f4c078))


## v0.26.5 (2023-09-13)

### Bug Fixes

- Motor_example.py help extended
  ([`a5c6ffa`](https://github.com/bec-project/bec_widgets/commit/a5c6ffaa024a0dd6901976c81ea9146e5be016ec))

### Refactoring

- Extreme config example
  ([`34c785b`](https://github.com/bec-project/bec_widgets/commit/34c785b92c95c682541980f0b729c195c545f339))


## v0.26.4 (2023-09-12)

### Bug Fixes

- Logic fixed
  ([`7cb56e9`](https://github.com/bec-project/bec_widgets/commit/7cb56e9e7f2cbeee5a141c4a52a3489c26963839))


## v0.26.3 (2023-09-12)


## v0.26.2 (2023-09-12)

### Bug Fixes

- Import with start/stop mode works again
  ([`cacc076`](https://github.com/bec-project/bec_widgets/commit/cacc076959cdd55218b74de2974d890e583c3d94))

- Import works for both modes
  ([`b867f25`](https://github.com/bec-project/bec_widgets/commit/b867f25c780ba97393ca65fe76c1cb492f365ded))


## v0.26.1 (2023-09-12)


## v0.26.0 (2023-09-12)

### Bug Fixes

- Removed scipy from eiger_plot.py
  ([`0e634ee`](https://github.com/bec-project/bec_widgets/commit/0e634ee2ac58b8be43b7f4e64fbc08ef08675aa1))

### Features

- Plot different signals and plot configurations based on different scans
  ([`57e6990`](https://github.com/bec-project/bec_widgets/commit/57e69907d55f7693e97d48026f3bb426adfb4870))

### Refactoring

- Config_example.yaml
  ([`7235038`](https://github.com/bec-project/bec_widgets/commit/723503851bbbb542177dc7a773388920e655d745))


## v0.25.1 (2023-09-12)

### Bug Fixes

- Mode lock in config to disable changing the mode for users
  ([`10ccf0c`](https://github.com/bec-project/bec_widgets/commit/10ccf0cc977cae30c0c185a920e15b9cf2def58f))

- Specific config for csaxs
  ([`8ff983f`](https://github.com/bec-project/bec_widgets/commit/8ff983f16e78d881582d4aaaa0261e10d9d62bf2))


## v0.25.0 (2023-09-12)

### Bug Fixes

- Extra columns works again
  ([`2123361`](https://github.com/bec-project/bec_widgets/commit/2123361ada9767333792d34de56d6f1447f67cda))

- Resize table is user controlled
  ([`63e3896`](https://github.com/bec-project/bec_widgets/commit/63e389672560e505159de2014846d1506b05633f))

### Features

- Combobox to switch between entries mode
  ([`f2fde2c`](https://github.com/bec-project/bec_widgets/commit/f2fde2cf5c4b219520eb0257c1c8e02ce66cde87))

### Refactoring

- Align_table_center as a static method
  ([`702e758`](https://github.com/bec-project/bec_widgets/commit/702e758812848c73052aca83512613085afb997c))

- Changed order of columns
  ([`14a0c92`](https://github.com/bec-project/bec_widgets/commit/14a0c92fb9a42716549ddacc3401d41249c0c295))


## v0.24.2 (2023-09-12)

### Bug Fixes

- Changes e20643
  ([`2657440`](https://github.com/bec-project/bec_widgets/commit/265744076cc53bd054b45c12de3bb24b23e1845c))


## v0.24.1 (2023-09-08)


## v0.24.0 (2023-09-08)

### Bug Fixes

- Typo fixed in mca_plot.py
  ([`3b12f1b`](https://github.com/bec-project/bec_widgets/commit/3b12f1bc1d65772fc3613f62013809445dcead7a))

### Features

- Histogramlut for mca_plot
  ([`ae04072`](https://github.com/bec-project/bec_widgets/commit/ae040727fc60160de8b50ac1af51fba676106e52))


## v0.23.0 (2023-09-08)

### Features

- Added key bindings and help dialog
  ([`ade893d`](https://github.com/bec-project/bec_widgets/commit/ade893d33d07f1190994de19b84d4021586bcbcb))


## v0.22.0 (2023-09-08)


## v0.21.2 (2023-09-08)

### Bug Fixes

- Moved mask as a last step of image processing
  ([`87d5467`](https://github.com/bec-project/bec_widgets/commit/87d546764318679cd80e56d17d590f0e31e51504))

### Features

- Added FFT
  ([`b984f0f`](https://github.com/bec-project/bec_widgets/commit/b984f0f36e2178690eaaec091d4a7b9443f2378f))


## v0.21.1 (2023-09-08)

### Bug Fixes

- Update_signal typo fixed
  ([`43f03b5`](https://github.com/bec-project/bec_widgets/commit/43f03b543083da9b743828139a92f87732187dd9))


## v0.21.0 (2023-09-08)


## v0.20.0 (2023-09-08)

### Bug Fixes

- Added missing .ui file to git
  ([`ae8fc94`](https://github.com/bec-project/bec_widgets/commit/ae8fc9497954ca49c16d76eaeea7ecc7659c1269))

- Path to mask fixed
  ([`ef42921`](https://github.com/bec-project/bec_widgets/commit/ef42921c9a585bce8a97fc8bb251e27a9455a771))

### Features

- Added functionality to load mask
  ([`33d1193`](https://github.com/bec-project/bec_widgets/commit/33d1193c9623b157cc74883184677a727b8e33ce))

- Added rotate and transpose logic
  ([`acd7a3b`](https://github.com/bec-project/bec_widgets/commit/acd7a3bc92746c7e56dc8699c4378d2ab778267f))


## v0.19.2 (2023-09-08)


## v0.19.1 (2023-09-08)

### Bug Fixes

- Rotation logic fixed
  ([`6733371`](https://github.com/bec-project/bec_widgets/commit/6733371c2ccb4e233d9aa9421e21d627978925d7))


## v0.19.0 (2023-09-08)

### Bug Fixes

- Rotation always counter-clockwise
  ([`00385ab`](https://github.com/bec-project/bec_widgets/commit/00385abbf98add7945af170b292774d377473a70))


## v0.18.1 (2023-09-08)

### Bug Fixes

- Online changes
  ([`29c983f`](https://github.com/bec-project/bec_widgets/commit/29c983fb268bb2dbcfe552453501ff42442f075f))

### Features

- Eiger_plot.py in example folder with new GUI
  ([`5cbedec`](https://github.com/bec-project/bec_widgets/commit/5cbedec5d9f6a6ae763e2cb336ecb40c4d3e1ed1))

- Rotation of the image to the left/right by 90, 180, 270 degree
  ([`327f6b3`](https://github.com/bec-project/bec_widgets/commit/327f6b3df300d1f88b475973a86175379688aa9b))

- Simulation stream with Gaussian peak in 1st quadrant
  ([`4fa8d46`](https://github.com/bec-project/bec_widgets/commit/4fa8d46631ff822d5465564434d173dd766a6b1a))


## v0.18.0 (2023-09-08)


## v0.17.1 (2023-09-08)

### Bug Fixes

- Start_device_consumer changed from EP device_status to scan_status
  ([`46a3981`](https://github.com/bec-project/bec_widgets/commit/46a3981e7dfd5ded7b7f325301d2a25c47abd16f))


## v0.17.0 (2023-09-07)

### Features

- Console arguments added for Redis port, device, and sub_device tag
  ([`fb52b2a`](https://github.com/bec-project/bec_widgets/commit/fb52b2a8e59fca556764e0dc32bd4edc167e31d3))

- Device_consumer is getting scanID and initialise stream_consumer
  ([`9271b91`](https://github.com/bec-project/bec_widgets/commit/9271b91113a3bbd46f0bffdaef7b50b629e4f44f))

- Eigerplot added
  ([`70d74c7`](https://github.com/bec-project/bec_widgets/commit/70d74c774d2b318d99c049f0f03743e77812df98))

- Plot flips every second row
  ([`c368871`](https://github.com/bec-project/bec_widgets/commit/c36887191914d23e85a1b480dac324be0eefb963))

- Simulation and simple 2D plot for mca card stream
  ([`bfef713`](https://github.com/bec-project/bec_widgets/commit/bfef71382e6a1180d750d2c800650942c5da7a21))

### Refactoring

- Functionalities separated to different methods
  ([`b7136e7`](https://github.com/bec-project/bec_widgets/commit/b7136e769ff2749d133aa3b95f5e0dad60ad300d))

- Project cleaned up
  ([`7d996ec`](https://github.com/bec-project/bec_widgets/commit/7d996ec8e7307b5909b83c43c306196624011056))


## v0.16.4 (2023-09-06)

### Bug Fixes

- Self.limit_map_data fixed to be initialised only with integers from limits
  ([`b62509a`](https://github.com/bec-project/bec_widgets/commit/b62509a28e970358c3ffd4f7d55c2a6bbef35970))


## v0.16.3 (2023-09-06)

### Bug Fixes

- Limit spinBoxes morphed to doubleSpinBoxes
  ([`a1264fe`](https://github.com/bec-project/bec_widgets/commit/a1264fe4e2e0c864c68786d6db16550f489b00fa))

### Documentation

- Pyqtgraph controls in help
  ([`2397af1`](https://github.com/bec-project/bec_widgets/commit/2397af140f2f9ee23ed5e62ef9bdf4d0aba249a1))

### Refactoring

- Code cleaned up
  ([`63744b0`](https://github.com/bec-project/bec_widgets/commit/63744b0fbfbef33e09206e436e51da4ca494d149))


## v0.16.2 (2023-09-06)

### Bug Fixes

- X and y motor can be linked again
  ([`f45512e`](https://github.com/bec-project/bec_widgets/commit/f45512e0ae9c189a1d26456333c5b348cd681ce7))

### Refactoring

- Code cleaned up
  ([`197ebad`](https://github.com/bec-project/bec_widgets/commit/197ebad7657cbfc5fe018bc28a7a7c489d2fd2da))


## v0.16.1 (2023-09-06)

### Bug Fixes

- Default values fixed from .yaml
  ([`8a6e2da`](https://github.com/bec-project/bec_widgets/commit/8a6e2daaf95cb5417951cbe3cca0cb3e909b08b4))


## v0.16.0 (2023-09-06)

### Bug Fixes

- Content always aligned to centre
  ([`74884a3`](https://github.com/bec-project/bec_widgets/commit/74884a37076cd047e2dc75e07246f73e5f93167e))

- Help extended
  ([`9fba033`](https://github.com/bec-project/bec_widgets/commit/9fba0334a0389f66344b84dd434d4d9a39b1565e))

- Table loads number of columns correctly
  ([`bf12963`](https://github.com/bec-project/bec_widgets/commit/bf129632471da2e6dc5d637a5b02c321d8d3dcac))

### Features

- Added help button
  ([`2087d19`](https://github.com/bec-project/bec_widgets/commit/2087d19d3c2349e160327880210a5cf129852f09))

- Additional columns can be added through .yaml
  ([`fa76acb`](https://github.com/bec-project/bec_widgets/commit/fa76acbd6dda1695add1c1159c4a96c33741a4c7))

- Additional extra rows takes values from previous row
  ([`1235294`](https://github.com/bec-project/bec_widgets/commit/1235294b034dae50ff9a2ea93bc1a318383cbbf5))

- Table can be exported to csv
  ([`772f18f`](https://github.com/bec-project/bec_widgets/commit/772f18fa09bef54c849d2fdd58e02e8dada84a4e))

- Table can be loaded from .csv
  ([`15d995f`](https://github.com/bec-project/bec_widgets/commit/15d995f66b892f55526bd8b0954b6886d8f861ea))

### Refactoring

- Change order of columns
  ([`3132b4f`](https://github.com/bec-project/bec_widgets/commit/3132b4fb4d544c3533d7de226ecd1768bd5e7876))


## v0.15.0 (2023-09-06)

### Bug Fixes

- Added float validator to the table
  ([`be1bd81`](https://github.com/bec-project/bec_widgets/commit/be1bd81d60373a0d9e776dc3f0d879d1bf905f7a))

- Coordinates markers are updated on the map, if X, Y in table manually is changed
  ([`0aa667b`](https://github.com/bec-project/bec_widgets/commit/0aa667b70d48356bdda59b879baa3862c5e2e756))

- Partial fix to table checkBox
  ([`75f5c8f`](https://github.com/bec-project/bec_widgets/commit/75f5c8fcd6e80288e1f3bc1b9c0c0b3edd1335bc))

- Table bug, when deleted multiple rows
  ([`9d83a45`](https://github.com/bec-project/bec_widgets/commit/9d83a455e899e3018364123707064882076c4eb0))

- Table bug, when user deleted row and wanted to go to the previous position
  ([`63e6d61`](https://github.com/bec-project/bec_widgets/commit/63e6d61c2e6f9cbc069c9d55c7006d18b6b34b4d))

- Table checkbox fixed
  ([`7e6244c`](https://github.com/bec-project/bec_widgets/commit/7e6244c5d3698e6fea944b9501064470b6c884c7))

### Features

- Step for x and y can be linked or separated
  ([`16ab746`](https://github.com/bec-project/bec_widgets/commit/16ab746f54007ee0647b6602b7d74a4a59401705))

- User can choose if to save coordinates when moving to absolute coordinates
  ([`6324199`](https://github.com/bec-project/bec_widgets/commit/632419929921fbe4e970149ce8d4e617566f71fc))

### Refactoring

- Change_step_size generalised to one function
  ([`aede198`](https://github.com/bec-project/bec_widgets/commit/aede1988ece9d40e2319b5342d761d53f4850882))

- Code cleaned up
  ([`1241fc7`](https://github.com/bec-project/bec_widgets/commit/1241fc7516ff61129f366bb8e032a674e1de89ab))

- Doublevalidationdelegate moved to qt_utils
  ([`ca099ec`](https://github.com/bec-project/bec_widgets/commit/ca099eced33dc72a00a123d837b509d8b8df3218))

- Init_ui separated into multiple sections for each ui functionality
  ([`b9920f3`](https://github.com/bec-project/bec_widgets/commit/b9920f3b6c6cd9ad1f8ac1ac41cd293e43c53c1e))

- Sync_step_sizes generalised to one function
  ([`9beaa8f`](https://github.com/bec-project/bec_widgets/commit/9beaa8f8cf28c0466c062d5f3e6ddede84af617d))


## v0.14.2 (2023-09-05)

### Bug Fixes

- Bec_config initialisation by command line argument
  ([`b7a1b8b`](https://github.com/bec-project/bec_widgets/commit/b7a1b8bca1b89df859c9ed0ed17862bb6d533de7))


## v0.14.1 (2023-09-05)


## v0.14.0 (2023-09-05)

### Bug Fixes

- Checkbox visibility toggle is working.
  ([`a178c43`](https://github.com/bec-project/bec_widgets/commit/a178c434b1d9efc1795b6f5115e2a8b9685ccdf2))

- Gui default tab changed to coordinates table
  ([`3c74fa5`](https://github.com/bec-project/bec_widgets/commit/3c74fa59b7b83976b13afc821c1333868e62a686))

- Highlight disapear with new motor
  ([`3fb8651`](https://github.com/bec-project/bec_widgets/commit/3fb8651dd5777861488928b414d5bdacb517d0e9))

- Motor position points can be switched on/off if points were deleted
  ([`5b30dfd`](https://github.com/bec-project/bec_widgets/commit/5b30dfd43fcbe4b9941e26cab76005ffeb21d95f))

- New points do not make invisible points visible again
  ([`fb10551`](https://github.com/bec-project/bec_widgets/commit/fb105513e52bcd9c62dfead16e91b45ecd817612))

- Saved coordinates can be removed from table and from the map again
  ([`c32e95a`](https://github.com/bec-project/bec_widgets/commit/c32e95a57d3faec46652b413581d830698855367))

### Features

- Enable gui button, in the case that motor movement is not finished
  ([`84155d2`](https://github.com/bec-project/bec_widgets/commit/84155d22640e229820fa5104975d2675f63cef31))

- Saved coordinates are shown on the map
  ([`0ca665a`](https://github.com/bec-project/bec_widgets/commit/0ca665a1e91d9c5dee9af0218c2e211de8304b26))


## v0.13.0 (2023-09-05)

### Bug Fixes

- Precision updated correctly
  ([`172ccc6`](https://github.com/bec-project/bec_widgets/commit/172ccc69056380abcddf572f668a4ddbd5d34eec))

- Spinbox limits in ui file
  ([`8de08cf`](https://github.com/bec-project/bec_widgets/commit/8de08cf9ccb092b3cfa5cf751f69fbf5edd2b217))

### Features

- Crosshair highlight at motor position
  ([`9228e5a`](https://github.com/bec-project/bec_widgets/commit/9228e5aea3d5e4192733539643654fd635c63559))

- Go, set, save current coordinates and keyboard shortcuts
  ([`5d6a328`](https://github.com/bec-project/bec_widgets/commit/5d6a328728a017eb4f1d191c96d2659800d41941))

- Increase step size double with key bindings
  ([`e9ef1e3`](https://github.com/bec-project/bec_widgets/commit/e9ef1e315bc7222c38c1f2f3f410f5cdff994f08))


## v0.12.0 (2023-09-04)

### Bug Fixes

- Error message if motor do not have limits attribute
  ([`bf93b02`](https://github.com/bec-project/bec_widgets/commit/bf93b02cdc82086b32e2bd16f4b506c1bb76c65d))

### Documentation

- Added documentation to all classes and methods
  ([`4afaa1b`](https://github.com/bec-project/bec_widgets/commit/4afaa1b0ce1f29e4193e6999ecc13b1f0f662213))

### Features

- Config from .yaml file
  ([`1a67758`](https://github.com/bec-project/bec_widgets/commit/1a677584708e1c91491fe84db169103bdda488e5))

- Removal of motor configurations from user
  ([`34212d4`](https://github.com/bec-project/bec_widgets/commit/34212d4d45c88a7bba75f289a25e5488ff95fc73))


## v0.11.0 (2023-09-04)

### Bug Fixes

- Colorbutton change now symbols as well
  ([`6d2e1c9`](https://github.com/bec-project/bec_widgets/commit/6d2e1c9d08595a45f502287c6490905e8df3db10))

- User selected colors are preserved with the new scan
  ([`8e7885f`](https://github.com/bec-project/bec_widgets/commit/8e7885f36dd2812e3285c4d2d101212055644c7b))

### Features

- Colorbutton next to each curve in the table to be able to set up colors
  ([`2c6719c`](https://github.com/bec-project/bec_widgets/commit/2c6719cf390e6638cadbc814eb0c085bb45c3c6c))


## v0.10.0 (2023-09-01)

### Bug Fixes

- Add max number of columns according to the number of plots
  ([`fbd71c1`](https://github.com/bec-project/bec_widgets/commit/fbd71c131386508a9ec7bb5963afefc13f8b1618))

- Bec_dispatcher.py can take multiple workers as a list
  ([`7bcf88d`](https://github.com/bec-project/bec_widgets/commit/7bcf88d5eb139aa3cf491185b9fb3f45aa5e39a2))

- Check if num_columns is not higher that actual number of plots
  ([`aac6e17`](https://github.com/bec-project/bec_widgets/commit/aac6e172f6e4583e751bee00db6f381aaff8ac69))

- Columns span generalised for any number of columns
  ([`2d851b6`](https://github.com/bec-project/bec_widgets/commit/2d851b6b4eb0002e32908c2effbfb79122f18c24))

- Config.yaml can be passed as a console argument to extreme.py
  ([`b8aa373`](https://github.com/bec-project/bec_widgets/commit/b8aa37321d6ac0ebd9f2237c8d2ed6594b614b57))

- More specific error messages
  ([`583e643`](https://github.com/bec-project/bec_widgets/commit/583e643dacac3d7aaa744751baef2da69f6f892e))

### Documentation

- Fixed documentation
  ([`2f7c1b9`](https://github.com/bec-project/bec_widgets/commit/2f7c1b92a9624741f6dea44fc8f3c19a8a506fd9))

- Updated documentation and TODOs
  ([`0ebe35a`](https://github.com/bec-project/bec_widgets/commit/0ebe35ac7a144db84c323f9ecb85dfdf6de66c21))

### Features

- Error messages if name or entry is wrong
  ([`415c4ee`](https://github.com/bec-project/bec_widgets/commit/415c4ee3f232c02ee5a00a82352c7fbb0d324449))

- Load and export configuration into .yaml from GUI
  ([`e527353`](https://github.com/bec-project/bec_widgets/commit/e5273539741a1261e69b1bf76af78c7c1ab0d901))

- Multi window interface created for extreme BL
  ([`69c38d6`](https://github.com/bec-project/bec_widgets/commit/69c38d67e4e9b8a30767f6f67defce6c5c2e5b16))

- Number of columns can be dynamically changed
  ([`65bfccc`](https://github.com/bec-project/bec_widgets/commit/65bfccce8fce158150652fead769721de805d99e))

### Refactoring

- Changed the .yaml structure and the logic of the whole app how to access
  ([`96a88d2`](https://github.com/bec-project/bec_widgets/commit/96a88d23154d7f5578ee742c91feb658a74d7ede))

- Moved colormap related static methods to qt_utils colors.py
  ([`1a06dd7`](https://github.com/bec-project/bec_widgets/commit/1a06dd75346fb9e85e2c0392ce8f48021c84a6fd))


## v0.9.0 (2023-08-29)

### Features

- Better color coding of curves
  ([`0eff18f`](https://github.com/bec-project/bec_widgets/commit/0eff18f5a074ea806d43d52ae72bf87f0187a26d))

- Migrate to .yaml config file instead of argparse
  ([`a9f1688`](https://github.com/bec-project/bec_widgets/commit/a9f16884b0b274e36fdb531b56a26343692a78f5))

### Refactoring

- X_value and y_values arguments separately
  ([`abd88f7`](https://github.com/bec-project/bec_widgets/commit/abd88f71098e0cc9fbab5506c12de3c71029d9ba))


## v0.8.1 (2023-08-29)

### Bug Fixes

- Added missing local .ui file
  ([`f0589b7`](https://github.com/bec-project/bec_widgets/commit/f0589b79ec7f50ee9d040b911d1874b4232659d5))


## v0.8.0 (2023-08-29)

### Bug Fixes

- Crosshair snaps correctly to x dataset
  ([`2ed5d72`](https://github.com/bec-project/bec_widgets/commit/2ed5d7208c42f8a1175a49236d706ebf503875e4))

- User can disable dap_worker and just choose signals to plot
  ([`cab5354`](https://github.com/bec-project/bec_widgets/commit/cab53543e644921df69c57c70ad2b3a03bbafcc1))

### Features

- Crosshair snapped to x, y data automatically, clicked coordinates glows
  ([`49ba6fe`](https://github.com/bec-project/bec_widgets/commit/49ba6feb3a8494336c5772a06e9569d611fc240a))

- Crosshair snaps to data, but it is activated with button due to debug
  ([`223f102`](https://github.com/bec-project/bec_widgets/commit/223f102aa9f0e625fecef37c827c55f9062330d7))

- Dap fit plotted as curve, data as scatter
  ([`118f6af`](https://github.com/bec-project/bec_widgets/commit/118f6af2b97188398a3dd0e2121f73328c53465b))

- Fit table hardcode to "gaussian_fit_worker_3"
  ([`3af57ab`](https://github.com/bec-project/bec_widgets/commit/3af57abc4888dfcd0224bf50708488dc8192be84))

- Oneplot can receive one motor and one monitor signal
  ([`ff545bf`](https://github.com/bec-project/bec_widgets/commit/ff545bf5c9e707f2dd9b43f9d059aa8605f3916b))

- Oneplot initialized as an example app for plotting motor vs monitor signals + dispatcher loop over
  msg
  ([`98c0c64`](https://github.com/bec-project/bec_widgets/commit/98c0c64e8577f7e40eb0324dfe97d0ae4670c3a2))

- User can specify tuple of (x,y) devices which wants to plot
  ([`3344f1b`](https://github.com/bec-project/bec_widgets/commit/3344f1b92a7e4f4ecd2e63c66aa01d3a4c325070))

### Refactoring

- Plot update via proxy
  ([`fc4b542`](https://github.com/bec-project/bec_widgets/commit/fc4b54239eaf3eb9608fb5f916ce61df5830f7c6))


## v0.7.0 (2023-08-28)

### Bug Fixes

- Init_motor_map receive motor position from motor_thread
  ([`95ead71`](https://github.com/bec-project/bec_widgets/commit/95ead7117e59e0979aec51b85b49537ab728cad4))

- Line_plot.py default changed back to "gauss_bpm"
  ([`64708bc`](https://github.com/bec-project/bec_widgets/commit/64708bc1b2e6a4256da9123d0215fc87e0afa455))

- Motor movement absolute fixed - movement by thread
  ([`11aa15f`](https://github.com/bec-project/bec_widgets/commit/11aa15fefda7433e885cc8586f93c97af83b0c48))

- Motor selection is disabled while motor is moving
  ([`c7e35d7`](https://github.com/bec-project/bec_widgets/commit/c7e35d7da69853343aa7eee53c8ad988eb490d93))

### Features

- Ability to choose how many points should be dimmed before reaching the threshold + total number of
  point which should be stored.
  ([`9eae697`](https://github.com/bec-project/bec_widgets/commit/9eae697df8a2f3961454db9ed397353f110c0e67))

- Controls are disabled while motor is moving and enabled when motor movement is finished
  ([`ed84293`](https://github.com/bec-project/bec_widgets/commit/ed842931971fbf87ed2f3e366eb822531ef5aacc))

- Delete coordinate table row by DELETE or BACKSPACE key
  ([`5dd0af6`](https://github.com/bec-project/bec_widgets/commit/5dd0af6894a5d97457d60ef18b098e40856e4875))

- Going to absolute coordinates saves coordinate in the table for later use with tag
  ([`8be98c9`](https://github.com/bec-project/bec_widgets/commit/8be98c9bb6af941a69c593c62d5c52339d2262bc))

- Keyboard shortcut to go to coordinates
  ([`3c0e595`](https://github.com/bec-project/bec_widgets/commit/3c0e5955d40a67935b8fb064d5c52fd3f29bd1a1))

- Labels of current motors are shown in motors limits
  ([`413e435`](https://github.com/bec-project/bec_widgets/commit/413e4356cfde6e2432682332e470eb69427ad397))

- Map of motor position
  ([`e6952a6`](https://github.com/bec-project/bec_widgets/commit/e6952a6d13c84487fd6ab08056f1f5b46d594b8a))

- Motor coordinates are now scatter instead of image
  ([`3f6d5c6`](https://github.com/bec-project/bec_widgets/commit/3f6d5c66411459703c402f7449e8b1abae9a2b08))

- Motor limits can be changed by spinBoxes
  ([`2d1665c`](https://github.com/bec-project/bec_widgets/commit/2d1665c76b8174d9fffa3442afa98fe1ea6ac207))

- Motor move to absolute (X,Y) coordinates
  ([`cbe27e4`](https://github.com/bec-project/bec_widgets/commit/cbe27e46cfb6282c71844641e1ed6059e8fa96bf))

- Motor selection
  ([`cab32be`](https://github.com/bec-project/bec_widgets/commit/cab32be0092185870b5a12398103475342c8b1fd))

- Motor_example.py created, motor samx and samy can be moved by buttons
  ([`947ba9f`](https://github.com/bec-project/bec_widgets/commit/947ba9f8b730e96082cb51ff6894734a0e119ca1))

- New GUI
  ([`0226188`](https://github.com/bec-project/bec_widgets/commit/0226188079f1dac4eece6b1a6fa330620f1504bc))

- Setting map according to motor limits
  ([`512e698`](https://github.com/bec-project/bec_widgets/commit/512e698e26d9eef05b4f430475ccc268b68ad632))

- Speed and frequency can be updated from GUI
  ([`f391a2f`](https://github.com/bec-project/bec_widgets/commit/f391a2fd004f1dc8187cfe12d60f856427ae01ec))

- Speed and frequency is retrieved from devices
  ([`ce98164`](https://github.com/bec-project/bec_widgets/commit/ce9816480b82373895b602d1a1bca7d1d9725f01))

- Stop movement function, one callback function for 2 motors, move_finished is emitted in move_motor
  function not in callback
  ([`187c748`](https://github.com/bec-project/bec_widgets/commit/187c748e87264448d5026d9fa2f15b5fc9a55949))

- Switch for keyboard shortcuts for motor movement
  ([`cac4562`](https://github.com/bec-project/bec_widgets/commit/cac45626fc9a315f9012b110760a92e27e5ed226))

- Table with coordinates getting initial coordinates of motor
  ([`92388c3`](https://github.com/bec-project/bec_widgets/commit/92388c3cab7e024978aaa2906afbd698015dec66))

- Total number of points, scatter size and number of point to dim after last position can be changed
  from GUI
  ([`e0b52fc`](https://github.com/bec-project/bec_widgets/commit/e0b52fcedca46d913d1677b45f9815eccd92e8f7))

### Refactoring

- Folder organization changed
  ([`a2f7aa5`](https://github.com/bec-project/bec_widgets/commit/a2f7aa58f9639b76b4243d4d5f5bf0efd7b98054))

- Getting motor limits and coordinates moved to MotorControl(QThread)
  ([`349c06b`](https://github.com/bec-project/bec_widgets/commit/349c06bcac6c61c96681a00dd846741898dedf30))

- Introduced MotorActions enum to replace hardcoded strings + project cleanup
  ([`7575c91`](https://github.com/bec-project/bec_widgets/commit/7575c91c9949a4c6b0c92efa24757509b476c086))

- Migrate to use just np.array for tracking position, only latest N points are being dimmed.
  ([`3e408b3`](https://github.com/bec-project/bec_widgets/commit/3e408b304ba6b755fc472ea0d39d457b93b55be9))

- Motor movement as a QThread
  ([`af2fcff`](https://github.com/bec-project/bec_widgets/commit/af2fcffd5f4efa49e3cd728e4d481665584af941))


## v0.6.3 (2023-08-17)

### Bug Fixes

- Crosshair handles dynamic changes of number of curves in 1D plot
  ([`242737b`](https://github.com/bec-project/bec_widgets/commit/242737b516af7c524a6c8a98db566815f0f4ab65))

### Documentation

- Crosshair class documentation
  ([`8a60cad`](https://github.com/bec-project/bec_widgets/commit/8a60cad9187df2b2bc93dc78dd01ceb42df9c9af))

### Testing

- Crosshair mouse_moved signals for 1D and 2D
  ([`2fa1755`](https://github.com/bec-project/bec_widgets/commit/2fa175517058c2fe8f41f3596b4855782e5c0a86))


## v0.6.2 (2023-08-17)

### Bug Fixes

- Correct coordinates for cursor table
  ([`ce54daf`](https://github.com/bec-project/bec_widgets/commit/ce54daf754cb2410790216585467c0ffcc8e3587))


## v0.6.1 (2023-08-14)

### Bug Fixes

- Crosshair snaps to correct coordinates also with logx and logy
  ([`167a891`](https://github.com/bec-project/bec_widgets/commit/167a891c474b09ef7738e473c4a2e89dbbcbe881))


## v0.6.0 (2023-08-11)

### Features

- New GUI for line_plot.py
  ([`b57b3bb`](https://github.com/bec-project/bec_widgets/commit/b57b3bb1afc7c85acc7ed328ac8a219f392869f1))

### Refactoring

- Rename line_plot to basic_plot
  ([`23c206d`](https://github.com/bec-project/bec_widgets/commit/23c206d550c0971a6090863ae0064d9988d41a7b))

- Renamed line_plot.ui to basic_plot.ui
  ([`3768015`](https://github.com/bec-project/bec_widgets/commit/37680152fb9945ec49410a75e9f80399c3d0bc32))


## v0.5.0 (2023-08-11)

### Bug Fixes

- Dispatcher argparse and scan_plot tests
  ([`67f619e`](https://github.com/bec-project/bec_widgets/commit/67f619ee897e0040c6310e67d69fbb2e0685293d))

- Gui event removing bugs
  ([`a9dd191`](https://github.com/bec-project/bec_widgets/commit/a9dd191629295ca476e2f9a1b9944ff355216583))

### Features

- Add generic connect function for slots
  ([`6a3df34`](https://github.com/bec-project/bec_widgets/commit/6a3df34cdfbec2434153362ded630305e5dc5e28))

- Add possibility to provide service config
  ([`8c9a9c9`](https://github.com/bec-project/bec_widgets/commit/8c9a9c93535ee77c0622b483a3157af367ebce1f))

### Refactoring

- Register scan_segment callback directly
  ([`dfce55b`](https://github.com/bec-project/bec_widgets/commit/dfce55b6751f27a2805ce683cb08859312650379))

* this allows to skip client.start() setup


## v0.4.0 (2023-08-11)

### Bug Fixes

- Fix examples when run directly as a script
  ([`cd11ee5`](https://github.com/bec-project/bec_widgets/commit/cd11ee51c1c725255e748a32b89a74487e84a631))

- Fixed logic in data subscription
  ([`c2d469b`](https://github.com/bec-project/bec_widgets/commit/c2d469b4543fcf237b274399b83969cc2213b61b))

- Module paths
  ([`e7f644c`](https://github.com/bec-project/bec_widgets/commit/e7f644c5079a8665d7d872eb0b27ed7da6cbd078))

- Plotting latest 1d curves
  ([`378be81`](https://github.com/bec-project/bec_widgets/commit/378be81bf6dd5e9239f8f1fb908cafc97161c79d))

- Q selection for gui_event signal
  ([`0bf452a`](https://github.com/bec-project/bec_widgets/commit/0bf452ad1b7d9ad941e2ef4b8d61ec4ed5266415))

- Scan_plot to accept metadata from dap signal
  ([`7bec0b5`](https://github.com/bec-project/bec_widgets/commit/7bec0b5e6c1663670f8fcc2fc6aa6c8b6df28b61))

* as a consequence of 18b5d46678619a972815532629ce96c121f5fcc9

- Testing the data structure of plotting
  ([`4fb0a3b`](https://github.com/bec-project/bec_widgets/commit/4fb0a3b058957f5b37227ff7c8e9bdf5259a1cde))

### Features

- 2d plot updating
  ([`d32088b`](https://github.com/bec-project/bec_widgets/commit/d32088b643a4d0613c32fb464a0a55a3b6b684d6))

- Add BECScanPlot2D
  ([`67905e8`](https://github.com/bec-project/bec_widgets/commit/67905e896c81383f57c268db544b3314104bda38))

- Add disconnect_dap_slot
  ([`1325704`](https://github.com/bec-project/bec_widgets/commit/1325704750ebab897e3dcae80c9d455bfbbf886f))

- Add display_ui_file.py
  ([`91d8ffa`](https://github.com/bec-project/bec_widgets/commit/91d8ffacffcbeebdf7623caf62e07244c4dcee16))

- Added Legend to plot
  ([`0feca4b`](https://github.com/bec-project/bec_widgets/commit/0feca4b1578820ec1f5f3ead3073e4d45c23798b))

- Added qt_utils package with general Crosshair function
  ([`5353fed`](https://github.com/bec-project/bec_widgets/commit/5353fed7bfe1819819fa3348ec93d2d0ba540628))

- Changed from PlotItem to GraphicsLayoutWidget, added LabelItem
  ([`075cc79`](https://github.com/bec-project/bec_widgets/commit/075cc79d6fa011803cf4a06fbff8faa951c1b59f))

- Cursor coordinate as a QTable
  ([`a999f76`](https://github.com/bec-project/bec_widgets/commit/a999f7669a12910ad66e10a6d2e75197b2dce1c2))

- Cursor universal for 1D and 2D
  ([`f75554b`](https://github.com/bec-project/bec_widgets/commit/f75554bd7b072207847956a8720b9a62c20ba2c8))

- Cursor universal signals
  ([`20e9516`](https://github.com/bec-project/bec_widgets/commit/20e951659558b7fc023e357bfe07d812c5fd020a))

- Emit the full bec message to slots
  ([`1bb3020`](https://github.com/bec-project/bec_widgets/commit/1bb30207038f3a54c0e96dbbbcd1ea7f6c70eca2))

* some widgets will require metadata for their operation

- Inherit from GraphicsView for consistency with 2D plot
  ([`d8c101c`](https://github.com/bec-project/bec_widgets/commit/d8c101cdd7f960a152a1f318911cac6eecf6bad4))

- Metadata available on_dap_update
  ([`18b5d46`](https://github.com/bec-project/bec_widgets/commit/18b5d46678619a972815532629ce96c121f5fcc9))

- Plotting from streamer
  ([`bb806c1`](https://github.com/bec-project/bec_widgets/commit/bb806c149dee88023ecb647b523cbd5189ea9001))

### Refactoring

- Changed from bec client to dispatcher
  ([`14e92e8`](https://github.com/bec-project/bec_widgets/commit/14e92e8d6839616191aa0a0cdae4ed04eaaa7520))

- Made client a module import
  ([`dc5fd99`](https://github.com/bec-project/bec_widgets/commit/dc5fd9959f6697a83694a9b923cea5996e2e87b1))

- Move plugins into a separate folder
  ([`b16406a`](https://github.com/bec-project/bec_widgets/commit/b16406a7fc1a6c169e3db466a0cdc2be50d74f5b))

- Use BECClient for cb on scan_segment
  ([`ff534ad`](https://github.com/bec-project/bec_widgets/commit/ff534ad67ffea1e7ebf94366a7c8f7b336cb8776))

- Widgets setup their own connections
  ([`87163fd`](https://github.com/bec-project/bec_widgets/commit/87163fde32cdc4fad3404cb6ac2bc3767db6f953))


## v0.3.0 (2023-07-19)

### Bug Fixes

- Add warning for non-existing signalz
  ([`48075e4`](https://github.com/bec-project/bec_widgets/commit/48075e4fe3187f6ac8d0b61f94f8df73b8fd6daf))

- Documentation and bugfix for mouse_moved
  ([`a460f3c`](https://github.com/bec-project/bec_widgets/commit/a460f3c0bd7b9e106a758bc330f361868407b1e3))

### Build System

- Fixed setup.cfg metadata
  ([`65b94ec`](https://github.com/bec-project/bec_widgets/commit/65b94ecd45b540f03346caf40dc67253b4b8f4c5))

### Continuous Integration

- Added security tests
  ([`81b6355`](https://github.com/bec-project/bec_widgets/commit/81b6355932a936be9156dfd9d7c92f868226d3ed))

- Fixed python-semantic-release version to 7.*
  ([`cc69cf9`](https://github.com/bec-project/bec_widgets/commit/cc69cf9b61fa23e447c48d70d0b9d72436a484fd))

- Fixed stage name
  ([`004faec`](https://github.com/bec-project/bec_widgets/commit/004faecc69a2638fc6bad4cfe6ff5be3a1e6f8d7))

### Documentation

- Add notes about qt designer install via conda-forge
  ([`d8038a8`](https://github.com/bec-project/bec_widgets/commit/d8038a8cd0efa3a16df403390164603e4e8afdd8))

- Added license
  ([`db2d33e`](https://github.com/bec-project/bec_widgets/commit/db2d33e8912dc493cce9ee7f09d8336155110079))

### Features

- Add auto-computed color_list from colormaps
  ([`3e1708b`](https://github.com/bec-project/bec_widgets/commit/3e1708bf48bc15a25c0d01242fff28d6db868e02))

- Add functionality for plotting multiple signals
  ([`10e2906`](https://github.com/bec-project/bec_widgets/commit/10e29064455f50bc3b66c55b4361575957db1489))

- Added ctrl_c from grum
  ([`8fee13a`](https://github.com/bec-project/bec_widgets/commit/8fee13a67bef3ed6ed6de9d47438f04687f548d8))

- Added lineplot widget
  ([`989a3f0`](https://github.com/bec-project/bec_widgets/commit/989a3f080839b98f1e1c2118600cddf449120124))

### Refactoring

- Added pylintrc file; cleanup
  ([`5e5c0ed`](https://github.com/bec-project/bec_widgets/commit/5e5c0ed980d7e6ea9c12b151f51bf79e1f580d52))

### Testing

- Add test for line_plot
  ([`d37fbf5`](https://github.com/bec-project/bec_widgets/commit/d37fbf5c4f0f413e5b295566027293be3b10b6af))

- Fixed client mock
  ([`9883caa`](https://github.com/bec-project/bec_widgets/commit/9883caa1b3c114e5d0e50014b8f1546bdd59b350))

- Removed deprecated waitforwindowshown method of qtbot
  ([`b790dd2`](https://github.com/bec-project/bec_widgets/commit/b790dd2d081e824f9094afc32546d4b70a018119))


## v0.2.1 (2023-07-13)

### Bug Fixes

- Fixed bec_lib dependency
  ([`86f4def`](https://github.com/bec-project/bec_widgets/commit/86f4deffd899111e8997010487ec54c6c62c43ab))

- Fixed setup config (wrong name)
  ([`947db1e`](https://github.com/bec-project/bec_widgets/commit/947db1e0f32b067e67f94a7c8321da5194b1547b))

### Build System

- Added black as dev dependency
  ([`b5f7b4f`](https://github.com/bec-project/bec_widgets/commit/b5f7b4feee63eda57af977c15993dfba48c210f6))

### Refactoring

- Added example usage within main statement
  ([`4ee18ac`](https://github.com/bec-project/bec_widgets/commit/4ee18ac3af2b414b6bf2757a02a8e86e94593db1))

### Testing

- Added tests for scan plot
  ([`f10de38`](https://github.com/bec-project/bec_widgets/commit/f10de383a84ad94b7ba4e089ab7bd103d4693a20))


## v0.2.0 (2023-07-13)

### Features

- Move ivan's qtwidgets to bec-widgets
  ([`34e5ed2`](https://github.com/bec-project/bec_widgets/commit/34e5ed2cf7e6128a51c110db8870d9560f2b2831))

### Refactoring

- Added .git_hook
  ([`550c368`](https://github.com/bec-project/bec_widgets/commit/550c36860efaad0a77b65d209d36b4eab0e5a650))


## v0.1.0 (2023-07-11)

### Build System

- Setting up repo
  ([`88f5aca`](https://github.com/bec-project/bec_widgets/commit/88f5aca2ddc8ad6d1681c674c5d845e076c4de8e))

### Continuous Integration

- Added ci file
  ([`fc6382b`](https://github.com/bec-project/bec_widgets/commit/fc6382b8c7bf407650a176669606e6dd2916bf41))

- Testing ci
  ([`b089903`](https://github.com/bec-project/bec_widgets/commit/b089903ad9bca7bd6bd9700910da45554f433e04))

- Testing ci
  ([`52f26d1`](https://github.com/bec-project/bec_widgets/commit/52f26d12ff11e8a773cb886daea82b16c181f135))

- Testing ci
  ([`e924337`](https://github.com/bec-project/bec_widgets/commit/e924337ccabfa7530aebf219c432dd373cd1fd9b))

- Testing ci
  ([`14c59f7`](https://github.com/bec-project/bec_widgets/commit/14c59f76fb465ec50aa8ef1f01c8560faa22ee8a))

- Testing ci
  ([`8be84a7`](https://github.com/bec-project/bec_widgets/commit/8be84a7eced5fc0176139accb03c0c4618318632))

- Testing ci
  ([`185fbe6`](https://github.com/bec-project/bec_widgets/commit/185fbe6061265dbc53106af50fbe16446d04d2a2))

- Testing ci
  ([`78fd26a`](https://github.com/bec-project/bec_widgets/commit/78fd26ad8dfaaa67107c8ab41ac1d75c6bea0c30))

- Testing ci
  ([`0b7a659`](https://github.com/bec-project/bec_widgets/commit/0b7a659d88c13b73bfdbd71059abe45bcbca5898))

- Testing ci
  ([`4250d47`](https://github.com/bec-project/bec_widgets/commit/4250d47ff885f2863d41a31b8e7dea090164db6c))

### Features

- Added config plotter
  ([`db274c6`](https://github.com/bec-project/bec_widgets/commit/db274c644f643f830c35b6a92edd328bf7e24f59))
