# External Data Index

Large ORCA files are stored outside Git. Add one row for each external file or
folder so the calculation can be recovered.

| ID | Project path | Content | Storage location | SHA-256 | Notes |
|---|---|---|---|---|---|
| EXT-S1-TEST-OPT | `02_calcs/test/jobs/water_opt_b3lyp_d3_svp_v3/` | Full water optimization job | `C:\Users\Cui Zhihao\QuantumChem\external_data\camphor_nmr\stage1\test\water_opt_b3lyp_d3_svp_v3` | `6BBCAAE9CA69D3E6D59F252C82D75973E61200E72C659E19E4340DD59318B975` | SHA-256 is for `<job>.out`; directory also has `.gbw`, `.densities`, `.engrad`, `.xyz` |
| EXT-S1-TEST-FREQ | `02_calcs/test/jobs/water_freq_b3lyp_d3_svp_v4/` | Full water frequency job | `C:\Users\Cui Zhihao\QuantumChem\external_data\camphor_nmr\stage1\test\water_freq_b3lyp_d3_svp_v4` | `8277DF9A61C9C31C8FF490C03CBEC5E8CEF5E9A1191E997278E70B16961C753F` | SHA-256 is for `<job>.out`; directory also has `.gbw`, `.densities`, `.hess` |
| EXT-S1-TEST-NMR-SVP | `02_calcs/test/jobs/water_nmr_b3lyp_def2svp_v3/` | Full water def2-SVP NMR job | `C:\Users\Cui Zhihao\QuantumChem\external_data\camphor_nmr\stage1\test\water_nmr_b3lyp_def2svp_v3` | `F176437E4A1B6FCFE9AC572468CDA71462960E681CEF1F7F1A6799C87BF30BA7` | SHA-256 is for `<job>.out` |
| EXT-S1-TEST-NMR-TZVP | `02_calcs/test/jobs/water_nmr_b3lyp_def2tzvp_v3/` | Full water def2-TZVP NMR job | `C:\Users\Cui Zhihao\QuantumChem\external_data\camphor_nmr\stage1\test\water_nmr_b3lyp_def2tzvp_v3` | `59EED52E5BDACA2D0A35685517F75542AD632032611C32D03B73460E80D0A37A` | SHA-256 is for `<job>.out` |
| EXT-S1-TEST-NMR-PCSSEG2 | `02_calcs/test/jobs/water_nmr_b3lyp_pcsseg2_v3/` | Full water pcSseg-2 NMR job | `C:\Users\Cui Zhihao\QuantumChem\external_data\camphor_nmr\stage1\test\water_nmr_b3lyp_pcsseg2_v3` | `B696E8C397D6FC7DDF71E01D2314FB45FA71968A7A202AD0C03DF7B3B8E3E317` | SHA-256 is for `<job>.out` |
| EXT-S1-CAMPHOR-OPT | `02_calcs/b3lyp_opt_freq/jobs/camphor_opt_b3lyp_d3_svp_v1/` | Full camphor optimization job | `C:\Users\Cui Zhihao\QuantumChem\external_data\camphor_nmr\stage1\production\camphor_opt_b3lyp_d3_svp_v1` | `F90178CC4228F23BBC9C5A423D2F5B779E38F746B53ED15D2B660D82EF64E9BB` | SHA-256 is for `<job>.out`; directory has `.gbw`, `.densities`, `.engrad`, `.xyz`, trajectory |
| EXT-S1-CAMPHOR-FREQ | `02_calcs/b3lyp_opt_freq/jobs/camphor_freq_b3lyp_d3_svp_v1/` | Full camphor frequency job | `C:\Users\Cui Zhihao\QuantumChem\external_data\camphor_nmr\stage1\production\camphor_freq_b3lyp_d3_svp_v1` | `5CE96A60F096113DBE0A58A72D48CE4E6842DFCEF606051D9FA296EED85EC2DB` | SHA-256 is for `<job>.out`; directory has `.gbw`, `.densities`, `.hess` |
| EXT-S1-TMS-OPT | `02_calcs/tms_b3lyp/jobs/tms_opt_b3lyp_d3_svp_v1/` | Full TMS optimization job | `C:\Users\Cui Zhihao\QuantumChem\external_data\camphor_nmr\stage1\production\tms_opt_b3lyp_d3_svp_v1` | `ADB75AE1891AA49F86C7AF6362DE5A3FB02887159D86BD6CAB6293C4871F2AB9` | SHA-256 is for `<job>.out`; directory has `.gbw`, `.densities`, `.engrad`, `.xyz` |
| EXT-S1-TMS-FREQ | `02_calcs/tms_b3lyp/jobs/tms_freq_b3lyp_d3_svp_v1/` | Full TMS frequency job | `C:\Users\Cui Zhihao\QuantumChem\external_data\camphor_nmr\stage1\production\tms_freq_b3lyp_d3_svp_v1` | `3F640423B64B25104D519B37B67B2D3535C3BA97A98BC7E3AAD8934A51977DEF` | SHA-256 is for `<job>.out`; directory has `.gbw`, `.densities`, `.hess` |
| EXT-S1-TMS-NMR-TZVP | `02_calcs/tms_b3lyp/jobs/tms_nmr_b3lyp_def2tzvp_v1/` | Full TMS def2-TZVP GIAO NMR job | `C:\Users\Cui Zhihao\QuantumChem\external_data\camphor_nmr\stage1\production\tms_nmr_b3lyp_def2tzvp_v1` | `996747AE33C50912C858AC60EA18838ADB28C4FE9FF5C49D0079CADA21715327` | SHA-256 is for `<job>.out` |
| EXT-S1-CAMPHOR-NMR-TZVP | `02_calcs/nmr_b3lyp_tzvp/jobs/camphor_nmr_b3lyp_def2tzvp_v1/` | Full camphor def2-TZVP GIAO NMR job | `C:\Users\Cui Zhihao\QuantumChem\external_data\camphor_nmr\stage1\production\camphor_nmr_b3lyp_def2tzvp_v1` | `ADFE49C497AF6C6655C4C32BBE8E23476290446FD9762208B508EFB9259F7AB7` | SHA-256 is for `<job>.out` |

Recommended storage: OneDrive, Google Drive, university cloud, or an external
drive. Record the exact folder name and, when possible, a SHA-256 checksum.
