# Insights Summary

Findings from the cleaned synthetic dataset (3,000 orders across 40 restaurants, 2,990 valid deliveries after excluding 10 outliers).

1. **Traffic is the main recorded delay cause (31.97% of late deliveries):**
   Out of 760 valid delayed orders, **Traffic** accounts for 243 orders (31.97%, average delay 15.21 min). **Restaurant delay** is the next largest named cause with 106 orders (13.95%) and the highest average delay at 15.58 min, followed by **Weather** (92 orders, 12.11%, avg 14.53 min), **Rider shortage** (81 orders, 10.66%, avg 12.90 min), and **Address issue** (59 orders, 7.76%, avg 12.85 min). Another 179 delayed orders (23.55%) had no cause recorded (`Not recorded`) and show a much smaller average delay of 4.22 min.

2. **Late deliveries receive noticeably lower ratings:**
   Among rated valid orders, on-time orders (`is_delayed = 'N'`, 1,973 orders) average **3.72 stars**, while delayed orders (`is_delayed = 'Y'`, 659 orders) average **2.82 stars** — a drop of 0.90 stars.

3. **Longer distance increases delivery time:**
   Distance and delivery time have a positive correlation of **0.559** across valid orders (`is_outlier = 'N'`).

4. **Cuisine and city differences:**
   - **Fastest and highest-rated cuisine:** **South Indian** averages 32.27 min delivery time and 3.89 rating (475 valid orders), while **North Indian** is slowest at 35.71 min (3.14 rating) and **Biryani** has the lowest average rating at 3.03.
   - **City comparison:** **Pune** has the fastest average delivery (33.60 min) and highest rating (3.72), whereas **Noida** averages 35.53 min and 3.24 stars.

5. **Top restaurants combine speed and consistency (and R040 is filtered out):**
   **R020** ranks #1 with an average rating of **4.51** and **28.40 min** delivery time, followed closely by **R011** (**4.49**, **28.42 min**). A tie at **4.26** rating between **R025** and **R010** is broken by delivery speed (30.58 min vs 31.13 min). **R040** holds a 5.00 rating across 5 orders and is correctly excluded by the 30-order threshold.
