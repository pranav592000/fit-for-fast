# Make a Tableau Public version

Anything you save to Tableau Public can be seen by everyone. This workbook holds only public match data.

1. Install the free Tableau Desktop Public Edition and create an account.
2. Choose **Connect > Microsoft Excel** and open `workbook/fit_for_fast_data.xlsx`.
3. Drag the **Bowler_years** sheet onto the canvas.
4. Create a calculated field called **Heavy week**: `IF [Peak 7Day Balls] >= 234 THEN 1 ELSE 0 END`
   If Tableau shows the balls field under a slightly different name, drag it into the formula.
5. Create a calculated field called **Age group**: `IF ISNULL([Age]) THEN "Unknown" ELSEIF [Age] < 23 THEN "Under 23" ELSEIF [Age] < 25 THEN "23 to 24" ELSEIF [Age] < 30 THEN "25 to 29" ELSE "30 and over" END`
6. Put **Age group** on Rows and **AVG(Heavy week)** on Columns, and format it as a percentage. You should see 69%, 71%, 74% and 79%.
7. Add **Country** and **Year** as filters, then choose **Server > Tableau Public > Save to Tableau Public**.

Show the scope statement on the page: match bowling only, with no training, nets, sudden jumps or rest days.
