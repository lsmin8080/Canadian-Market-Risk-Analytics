-- =========================================================
-- Canadian Market Risk Analytics
-- Risk Reporting Queries
-- Database: canadian_market_risk
-- =========================================================


-- ---------------------------------------------------------
-- 1. Worst 10 Portfolio Loss Days
-- ---------------------------------------------------------

SELECT
    date,
    portfolio_return,
    portfolio_pnl
FROM portfolio_daily_risk
ORDER BY portfolio_pnl ASC
LIMIT 10;


-- ---------------------------------------------------------
-- 2. Largest 99% Historical VaR Breaches
-- ---------------------------------------------------------

SELECT
    date,
    actual_loss,
    historical_var_99,
    actual_loss - historical_var_99 AS breach_amount
FROM var_backtesting
WHERE historical_breach_99 = TRUE
ORDER BY breach_amount DESC
LIMIT 20;


-- ---------------------------------------------------------
-- 3. Largest 99% Parametric VaR Breaches
-- ---------------------------------------------------------

SELECT
    date,
    actual_loss,
    parametric_var_99,
    actual_loss - parametric_var_99 AS breach_amount
FROM var_backtesting
WHERE parametric_breach_99 = TRUE
ORDER BY breach_amount DESC
LIMIT 20;


-- ---------------------------------------------------------
-- 4. VaR Breach Summary
-- ---------------------------------------------------------

SELECT
    COUNT(*) AS observations,

    SUM(
        CASE
            WHEN historical_breach_95 = TRUE
            THEN 1
            ELSE 0
        END
    ) AS historical_95_breaches,

    ROUND(
        100.0
        * SUM(
            CASE
                WHEN historical_breach_95 = TRUE
                THEN 1
                ELSE 0
            END
        )
        / COUNT(*),
        2
    ) AS historical_95_breach_rate_pct,

    SUM(
        CASE
            WHEN parametric_breach_95 = TRUE
            THEN 1
            ELSE 0
        END
    ) AS parametric_95_breaches,

    ROUND(
        100.0
        * SUM(
            CASE
                WHEN parametric_breach_95 = TRUE
                THEN 1
                ELSE 0
            END
        )
        / COUNT(*),
        2
    ) AS parametric_95_breach_rate_pct,

    SUM(
        CASE
            WHEN historical_breach_99 = TRUE
            THEN 1
            ELSE 0
        END
    ) AS historical_99_breaches,

    ROUND(
        100.0
        * SUM(
            CASE
                WHEN historical_breach_99 = TRUE
                THEN 1
                ELSE 0
            END
        )
        / COUNT(*),
        2
    ) AS historical_99_breach_rate_pct,

    SUM(
        CASE
            WHEN parametric_breach_99 = TRUE
            THEN 1
            ELSE 0
        END
    ) AS parametric_99_breaches,

    ROUND(
        100.0
        * SUM(
            CASE
                WHEN parametric_breach_99 = TRUE
                THEN 1
                ELSE 0
            END
        )
        / COUNT(*),
        2
    ) AS parametric_99_breach_rate_pct

FROM var_backtesting;


-- ---------------------------------------------------------
-- 5. Risk Contribution Ranking
-- ---------------------------------------------------------

SELECT
    index AS asset,
    weight,
    percentage_risk_contribution,
    annualized_component_risk
FROM risk_contribution
ORDER BY percentage_risk_contribution DESC;


-- ---------------------------------------------------------
-- 6. Capital Weight vs Risk Contribution
-- ---------------------------------------------------------

SELECT
    index AS asset,

    ROUND(
        100.0 * weight,
        2
    ) AS portfolio_weight_pct,

    ROUND(
        100.0 * percentage_risk_contribution,
        2
    ) AS risk_contribution_pct,

    ROUND(
        100.0
        * (
            percentage_risk_contribution
            - weight
        ),
        2
    ) AS risk_minus_weight_pct

FROM risk_contribution

ORDER BY risk_minus_weight_pct DESC;


-- ---------------------------------------------------------
-- 7. Hypothetical Stress Scenario Ranking
-- ---------------------------------------------------------

SELECT
    scenario,
    portfolio_return,
    portfolio_loss_cad
FROM hypothetical_stress
ORDER BY portfolio_loss_cad DESC;


-- ---------------------------------------------------------
-- 8. Historical Stress Scenario Ranking
-- ---------------------------------------------------------

SELECT
    scenario,
    date,
    portfolio_return,
    portfolio_loss_cad
FROM historical_stress
ORDER BY portfolio_loss_cad DESC;


-- ---------------------------------------------------------
-- 9. Monthly Portfolio Risk Summary
-- ---------------------------------------------------------

SELECT
    DATE_TRUNC(
        'month',
        date::date
    ) AS month,

    ROUND(
        AVG(portfolio_return)::numeric,
        6
    ) AS avg_daily_return,

    ROUND(
        STDDEV_SAMP(portfolio_return)::numeric,
        6
    ) AS daily_volatility,

    ROUND(
        MIN(portfolio_pnl)::numeric,
        2
    ) AS worst_daily_pnl,

    ROUND(
        MAX(portfolio_pnl)::numeric,
        2
    ) AS best_daily_pnl

FROM portfolio_daily_risk

GROUP BY
    DATE_TRUNC(
        'month',
        date::date
    )

ORDER BY month;


-- ---------------------------------------------------------
-- 10. Annual Portfolio Risk Summary
-- ---------------------------------------------------------

SELECT
    EXTRACT(
        YEAR FROM date::date
    ) AS year,

    ROUND(
        AVG(portfolio_return)::numeric,
        6
    ) AS avg_daily_return,

    ROUND(
        STDDEV_SAMP(portfolio_return)::numeric,
        6
    ) AS daily_volatility,

    ROUND(
        MIN(portfolio_pnl)::numeric,
        2
    ) AS worst_daily_pnl,

    ROUND(
        MAX(portfolio_pnl)::numeric,
        2
    ) AS best_daily_pnl

FROM portfolio_daily_risk

GROUP BY
    EXTRACT(
        YEAR FROM date::date
    )

ORDER BY year;


-- ---------------------------------------------------------
-- 11. Breaches by Year
-- ---------------------------------------------------------

SELECT
    EXTRACT(
        YEAR FROM date::date
    ) AS year,

    SUM(
        CASE
            WHEN historical_breach_99 = TRUE
            THEN 1
            ELSE 0
        END
    ) AS historical_99_breaches,

    SUM(
        CASE
            WHEN parametric_breach_99 = TRUE
            THEN 1
            ELSE 0
        END
    ) AS parametric_99_breaches

FROM var_backtesting

GROUP BY
    EXTRACT(
        YEAR FROM date::date
    )

ORDER BY year;


-- ---------------------------------------------------------
-- 12. Largest Losses with VaR Comparison
-- ---------------------------------------------------------

SELECT
    date,
    actual_loss,
    historical_var_99,
    parametric_var_99,

    actual_loss
        - historical_var_99
        AS excess_over_historical_var,

    actual_loss
        - parametric_var_99
        AS excess_over_parametric_var

FROM var_backtesting

ORDER BY actual_loss DESC

LIMIT 15;