# Break-even / Sensitivity Analysis

Cached data only. Analyses are run sequentially, not as a nested full-grid stress test.

## Key Answers

- Minimum fee structure required: fee multiplier break-even = not reached; even zero fees remains avg_net_return=-0.000897, implying rebates/non-fee improvement of about 0.0897% per trade would still be needed.
- Minimum maker fill rate required: both-maker break-even fill rate = not reached in tested grid.
- Minimum funding multiple required: grid break-even = not reached; analytical all-taker multiple is about 68.4x, both-maker 100% fill is about 39.5x.
- Whether Bucket B is closer to viability: no; Bucket B avg_net_return=-0.003605, major avg_net_return=-0.002897.
- Dominant problem: fees plus insufficient funding. Base avg_gross_funding=0.000043, avg_total_cost=0.002940.
- Should retail traders stop here: yes for funding spread arbitrage under non-VIP realistic execution assumptions.
- Timestamp arbitrage next: yes, but only as research; it tests a different edge source than static spread, and execution risk must be modeled first.
- final_conclusion: Funding spread arbitrage is structurally unsuitable for retail traders under realistic execution assumptions.

## Scenario Summary

| analysis | scenario | fill_rate | funding_mult | slippage_mult | fee_mult | entry_min | exit_sec | trade_count | win_rate | avg_gross_funding | avg_total_cost | avg_net_return | total_net_pnl |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| fee_maker | all_taker | 1.000000 | nan | nan | nan | nan | nan | 126 | 0.000000 | 0.000043 | 0.002940 | -0.002897 | -365.070243 |
| fee_maker | both_maker | 0.300000 | nan | nan | nan | nan | nan | 126 | 0.000000 | 0.000043 | 0.001000 | -0.000987 | -124.389073 |
| fee_maker | both_maker | 0.500000 | nan | nan | nan | nan | nan | 126 | 0.000000 | 0.000043 | 0.001200 | -0.001179 | -148.515122 |
| fee_maker | both_maker | 0.700000 | nan | nan | nan | nan | nan | 126 | 0.000000 | 0.000043 | 0.001400 | -0.001370 | -172.641170 |
| fee_maker | both_maker | 1.000000 | nan | nan | nan | nan | nan | 126 | 0.000000 | 0.000043 | 0.001700 | -0.001657 | -208.830243 |
| fee_maker | one_maker_one_taker | 0.300000 | nan | nan | nan | nan | nan | 126 | 0.000000 | 0.000043 | 0.001210 | -0.001197 | -150.849073 |
| fee_maker | one_maker_one_taker | 0.500000 | nan | nan | nan | nan | nan | 126 | 0.000000 | 0.000043 | 0.001550 | -0.001529 | -192.615122 |
| fee_maker | one_maker_one_taker | 0.700000 | nan | nan | nan | nan | nan | 126 | 0.000000 | 0.000043 | 0.001890 | -0.001860 | -234.381170 |
| fee_maker | one_maker_one_taker | 1.000000 | nan | nan | nan | nan | nan | 126 | 0.000000 | 0.000043 | 0.002400 | -0.002357 | -297.030243 |
| fee_level | nan | nan | nan | nan | 0.000000 | nan | nan | 126 | 0.000000 | 0.000043 | 0.000940 | -0.000897 | -113.070243 |
| fee_level | nan | nan | nan | nan | 0.100000 | nan | nan | 126 | 0.000000 | 0.000043 | 0.001140 | -0.001097 | -138.270243 |
| fee_level | nan | nan | nan | nan | 0.250000 | nan | nan | 126 | 0.000000 | 0.000043 | 0.001440 | -0.001397 | -176.070243 |
| fee_level | nan | nan | nan | nan | 0.500000 | nan | nan | 126 | 0.000000 | 0.000043 | 0.001940 | -0.001897 | -239.070243 |
| fee_level | nan | nan | nan | nan | 0.750000 | nan | nan | 126 | 0.000000 | 0.000043 | 0.002440 | -0.002397 | -302.070243 |
| fee_level | nan | nan | nan | nan | 1.000000 | nan | nan | 126 | 0.000000 | 0.000043 | 0.002940 | -0.002897 | -365.070243 |
| funding_mult | nan | nan | 0.500000 | nan | nan | nan | nan | 126 | 0.000000 | 0.000022 | 0.002940 | -0.002919 | -367.779818 |
| funding_mult | nan | nan | 1.000000 | nan | nan | nan | nan | 126 | 0.000000 | 0.000043 | 0.002940 | -0.002897 | -365.070243 |
| funding_mult | nan | nan | 1.500000 | nan | nan | nan | nan | 126 | 0.000000 | 0.000065 | 0.002940 | -0.002876 | -362.360668 |
| funding_mult | nan | nan | 2.000000 | nan | nan | nan | nan | 126 | 0.000000 | 0.000086 | 0.002940 | -0.002854 | -359.651093 |
| funding_mult | nan | nan | 3.000000 | nan | nan | nan | nan | 126 | 0.000000 | 0.000129 | 0.002940 | -0.002811 | -354.231943 |
| funding_mult | nan | nan | 5.000000 | nan | nan | nan | nan | 126 | 0.000000 | 0.000215 | 0.002940 | -0.002725 | -343.393643 |
| slippage_mult | nan | nan | nan | 0.500000 | nan | nan | nan | 126 | 0.000000 | 0.000043 | 0.002640 | -0.002597 | -327.270243 |
| slippage_mult | nan | nan | nan | 1.000000 | nan | nan | nan | 126 | 0.000000 | 0.000043 | 0.002940 | -0.002897 | -365.070243 |
| slippage_mult | nan | nan | nan | 2.000000 | nan | nan | nan | 126 | 0.000000 | 0.000043 | 0.003540 | -0.003497 | -440.670243 |
| slippage_mult | nan | nan | nan | 5.000000 | nan | nan | nan | 126 | 0.000000 | 0.000043 | 0.005340 | -0.005297 | -667.470243 |
| timing | nan | nan | nan | nan | nan | 1.000000 | 10.000000 | 126 | 0.000000 | 0.000043 | 0.002773 | -0.002730 | -343.938477 |
| timing | nan | nan | nan | nan | nan | 1.000000 | 30.000000 | 126 | 0.000000 | 0.000043 | 0.002790 | -0.002747 | -346.170243 |
| timing | nan | nan | nan | nan | nan | 1.000000 | 60.000000 | 126 | 0.000000 | 0.000043 | 0.002814 | -0.002771 | -349.094084 |
| timing | nan | nan | nan | nan | nan | 1.000000 | 180.000000 | 126 | 0.000000 | 0.000043 | 0.002885 | -0.002842 | -358.133814 |
| timing | nan | nan | nan | nan | nan | 3.000000 | 10.000000 | 126 | 0.000000 | 0.000043 | 0.002858 | -0.002815 | -354.731307 |
| timing | nan | nan | nan | nan | nan | 3.000000 | 30.000000 | 126 | 0.000000 | 0.000043 | 0.002870 | -0.002827 | -356.140470 |
| timing | nan | nan | nan | nan | nan | 3.000000 | 60.000000 | 126 | 0.000000 | 0.000043 | 0.002885 | -0.002842 | -358.133814 |
| timing | nan | nan | nan | nan | nan | 3.000000 | 180.000000 | 126 | 0.000000 | 0.000043 | 0.002940 | -0.002897 | -365.070243 |
| timing | nan | nan | nan | nan | nan | 5.000000 | 10.000000 | 126 | 0.000000 | 0.000043 | 0.002919 | -0.002876 | -362.347159 |
| timing | nan | nan | nan | nan | nan | 5.000000 | 30.000000 | 126 | 0.000000 | 0.000043 | 0.002928 | -0.002885 | -363.460988 |
| timing | nan | nan | nan | nan | nan | 5.000000 | 60.000000 | 126 | 0.000000 | 0.000043 | 0.002940 | -0.002897 | -365.070243 |
| timing | nan | nan | nan | nan | nan | 5.000000 | 180.000000 | 126 | 0.000000 | 0.000043 | 0.002987 | -0.002944 | -370.917924 |
| timing | nan | nan | nan | nan | nan | 10.000000 | 10.000000 | 126 | 0.000000 | 0.000043 | 0.003031 | -0.002988 | -376.474816 |
| timing | nan | nan | nan | nan | nan | 10.000000 | 30.000000 | 126 | 0.000000 | 0.000043 | 0.003037 | -0.002994 | -377.274943 |
| timing | nan | nan | nan | nan | nan | 10.000000 | 60.000000 | 126 | 0.000000 | 0.000043 | 0.003047 | -0.003004 | -378.451685 |
| timing | nan | nan | nan | nan | nan | 10.000000 | 180.000000 | 126 | 0.000000 | 0.000043 | 0.003082 | -0.003039 | -382.910337 |
| bucket_compare | nan | nan | nan | nan | nan | nan | nan | 294 | 0.000000 | 0.000048 | 0.003653 | -0.003605 | -1059.789555 |
| bucket_compare | nan | nan | nan | nan | nan | nan | nan | 126 | 0.000000 | 0.000043 | 0.002940 | -0.002897 | -365.070243 |

## Charts

- fee_sensitivity.png
- maker_fill_sensitivity.png
- funding_multiple_sensitivity.png
- slippage_sensitivity.png
- timing_sensitivity.png

## Final Conclusion

Funding spread arbitrage is structurally unsuitable for retail traders under realistic execution assumptions.