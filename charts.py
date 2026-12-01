import pandas as pd
import plotly.express as px


def create_scatter_chart(filtered_df):
    scatter_df = (
        filtered_df.groupby(['household_id', 'education_level', 'income_before_taxes'])[
            'annual_amount'
        ]
        .sum()
        .reset_index()
    )
    fig = px.scatter(
        scatter_df,
        x="income_before_taxes",
        y="annual_amount",
        color="education_level",
        opacity=0.6,
        labels={
            "income_before_taxes": "Income Before Taxes ($)",
            "annual_amount": "Total Annual Spending ($)",
            "education_level": "Education",
        },
        template="plotly_white",
    )
    fig.update_traces(marker=dict(size=8, line=dict(width=0.5, color='DarkSlateGrey')))
    return fig


def create_category_bar(filtered_df):
    cat_spending = (
        filtered_df.groupby(['category_name', 'expense_type'])['annual_amount']
        .mean()
        .reset_index()
    )
    fig = px.bar(
        cat_spending.sort_values(by='annual_amount', ascending=True),
        x='annual_amount',
        y='category_name',
        color='expense_type',
        orientation='h',
        height=500,
        text='annual_amount',
        labels={
            'annual_amount': 'Avg Annual Spending ($)',
            'category_name': '',
            'expense_type': 'Expense Type',
        },
        color_discrete_map={'Essential': '#C2185B', 'Discretionary': '#F48FB1'},
        template="plotly_white",
    )
    fig.update_traces(
        texttemplate='$%{text:,.0f}',
        textposition='outside',
        marker_line_width=0,
    )
    fig.update_layout(
        xaxis=dict(showgrid=False, showticklabels=False, title=''),
        yaxis=dict(title='', tickfont=dict(size=13)),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        margin=dict(l=0, r=80, t=30, b=0),
    )
    return fig


def create_budget_pie(filtered_df):
    type_spending = (
        filtered_df.groupby('expense_type')['annual_amount'].sum().reset_index()
    )
    fig = px.pie(
        type_spending,
        names='expense_type',
        values='annual_amount',
        hole=0.65,
        color='expense_type',
        color_discrete_map={'Essential': '#C2185B', 'Discretionary': '#F48FB1'},
    )
    fig.update_traces(
        textposition='outside',
        textinfo='label+percent',
        marker=dict(line=dict(color='#FFFFFF', width=2.5)),
        hovertemplate="<b>%{label}</b><br>Amount: $%{value:,.0f}<extra></extra>",
    )
    fig.update_layout(
        showlegend=False,
        margin=dict(t=30, b=30, l=30, r=30),
        annotations=[
            dict(
                text='Total<br>Spending',
                x=0.5,
                y=0.5,
                font_size=16,
                showarrow=False,
                font=dict(color='#C2185B'),
            )
        ],
    )
    return fig


def create_demographic_sunburst(filtered_df):
    sun_df = (
        filtered_df.groupby(['region', 'education_level', 'expense_type'])[
            'annual_amount'
        ]
        .sum()
        .reset_index()
    )
    fig = px.sunburst(
        sun_df,
        path=['region', 'education_level', 'expense_type'],
        values='annual_amount',
        color='expense_type',
        color_discrete_map={
            'Essential': '#C2185B',
            'Discretionary': '#F48FB1',
            '(?)': '#F8BBD0',
        },
    )
    fig.update_traces(
        textinfo='label',
        insidetextorientation='radial',
        marker=dict(line=dict(color='#FFFFFF', width=1.5)),
        hovertemplate="<b>%{label}</b><br>Total Spending: $%{value:,.0f}<br>Share of Parent Category: %{percentParent:.1%}<extra></extra>",
    )
    fig.update_layout(margin=dict(t=20, b=20, l=20, r=20))
    return fig


def create_extremes_radar(hr_df, bs_df, view_mode):
    hr_cat = (
        hr_df.groupby(['category_name', 'expense_type'])['annual_amount']
        .mean()
        .reset_index()
    )
    hr_cat['Cohort'] = 'High Rollers (Top 10%)'
    hr_cat['pct_share'] = (hr_cat['annual_amount'] / hr_cat['annual_amount'].sum()) * 100

    bs_cat = (
        bs_df.groupby(['category_name', 'expense_type'])['annual_amount']
        .mean()
        .reset_index()
    )
    bs_cat['Cohort'] = 'Budget Savers (Bottom 10%)'
    bs_cat['pct_share'] = (bs_cat['annual_amount'] / bs_cat['annual_amount'].sum()) * 100

    radar_df = pd.concat([hr_cat, bs_cat])

    if view_mode == "Share of Total Spend (%)":
        r_col = 'pct_share'
        hover_fmt = "<b>%{theta}</b><br>Share of Spend: %{r:.1f}%<extra></extra>"
    else:
        r_col = 'annual_amount'
        hover_fmt = "<b>%{theta}</b><br>Avg Spend: $%{r:,.0f}<extra></extra>"

    fig = px.line_polar(
        radar_df,
        r=r_col,
        theta='category_name',
        color='Cohort',
        line_close=True,
        color_discrete_map={
            'High Rollers (Top 10%)': '#C2185B',
            'Budget Savers (Bottom 10%)': '#F48FB1',
        },
        template="plotly_white",
    )
    fig.update_traces(fill='toself', opacity=0.65, hovertemplate=hover_fmt)
    fig.update_layout(
        polar=dict(
            radialaxis=dict(visible=True, showticklabels=True, tickfont=dict(size=10)),
            angularaxis=dict(tickfont=dict(size=13, color='black')),
        ),
        legend=dict(orientation="h", yanchor="bottom", y=1.1, xanchor="center", x=0.5),
    )
    return fig


def create_treat_yourself_bubble(bubble_df, color_choice):
    fig = px.scatter(
        bubble_df,
        x="age",
        y="annual_amount",
        size="income_before_taxes",
        color=color_choice,
        size_max=45,
        opacity=0.7,
        hover_name="household_id",
        hover_data={
            "age": True,
            "annual_amount": ":$,.0f",
            "income_before_taxes": ":$,.0f",
            "treat_yourself_index": ":.1f%",
        },
        labels={
            "age": "Age of Reference Person",
            "annual_amount": "Annual Discretionary Spend ($)",
            "income_before_taxes": "Pre-Tax Income",
            "treat_yourself_index": "Treat Yourself Index (%)",
            color_choice: color_choice.replace("_", " ").title(),
        },
        template="plotly_white",
    )
    fig.update_traces(marker=dict(line=dict(width=1, color='#FFFFFF')))
    fig.update_layout(
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        margin=dict(t=40, b=20, l=20, r=20),
    )
    return fig