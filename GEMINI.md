# Cost scenario planning project

There's a dataset that evaluates pipe quality and measurable factors of physical oil/gas infrastucture, which you can find out more about here: https://www.kaggle.com/datasets/muhammadwaqas023/predictive-maintenance-oil-and-gas-pipeline-data

I've downloaded the dataset to this file: market_pipe_thickness_loss_dataset.csv

We're going to do some modelling on this dataset, and then create a scenario planning module that tries to estimate costs under different decision regimes. An utility can decide whether to *repair* a pipe or *replace* a pipe. The former will be cheaper in the short term but may cost more in the long term.

Let's break the task down as follows.

## Modelling

I want you to model some things

0) Create a jumpyter notebook file which you will add content to. Let's call this `analysis.ipynb`. If you'd prefer to start by just writing a .py file first, and then converting this to the ipynb, that's also fine.

1) Estimate the cost of *repair* versus *replace* for the pipe types. You'll need to do some online research for this. The costs should be a function of the Pipe_Size_mm, Thickness_mm, Material, and Grade. It's ok if you can't determine this exactly, just come up with estimates for these values based on what you are able to determine online. Summarize this research in the ipynb and store the cost estimates to be used later. (Note: it should generally be the cast that repair is *signifcantly* cheaper than replace, but let me know if that's not what you find.)

2) Assume that all of the variables in this dataset are observable *except* Condition. You'll need to create a model for the Condition. I would evaluate different models and determine which one has a better AUROC (you will need to consider a binary prediction problem, and I'd suggest perhaps using Critical vs. Normal/Moderate). Make sure to do this analysis carefully, give a full evaluate of the chosen model, and put this in the ipynb.

Since we are doing scenario planning, I'd also like to create a regression model to estimate certain time-dependent columns in the dataset: Corrosion_Impact_Percent, Thickness_Loss_mm, Material_Loss_Percent. You'll need a good time-dependent model for these, that uses the known value at a given time, and incorporates an increase in Time_Years. The goal here is the following: we want to consider what happens to the condition of the material as time goes on assuming we do not replace the pipe, and the addition of time is going to have an impact on the variables mentioned above, which will ultimately impact the Condition. Our model for Condition will require us to "fill in" values for the corrosion, thickness, etc. so we need to model these as well.

3) To generate a cost model, we need to think about what happens to the pipes over time. Let's assume that during each year, each pipe will have a FAILURE_EVENT with some probability that is a function of the Condition: FAILURE_EVENT occurs with probability 1% for Normal condition pipes, with probability 5% with Moderate condition pipes, and with probability 25% with Critical condition pipes. When a FAILURE_EVENT occurs, the utility can do a repair which addresses the immediate failure, but doesn't improve the condition of the pipe. Use your cost estimates from (1) above. In future years, the pipe may have another FAILURE_EVENT which will continue to cost money.

4) Simulation building. Let's now use this dataset to build simulations to consider costs over a 10 year horizon. For each scenario, we should run 100 simulations to get a decent sample of the outcomes and costs. The base simulation will assume that only repairs are completed when FAILURE_EVENT occurs on a pipe. In each year, we'll need to fill in the values of Corrosion_Impact_Percent, Thickness_Loss_mm, Material_Loss_Percent according to our estimated model, and then fill in estimates of the probabilities of Condition as a function of these. We then sample whether FAILURE_EVENT occurs, and record the cost of this event.

We should be able to determine alternative scenarios where the utility decides to replace the pipe in certain instances. I have a proposal for how the decision to replace should go, although feel free to propose alternatives: a replacement should occur instead of a repair whenever the cost_benefit_score is high enough, where cost_benefit_score is the product of the estimated probability that FAILURE_EVENT occurs this year *times* the ratio of the cost of replacement to cost of repair. I think there ought to be a "replacement propensity" parameter that determines the exact threshold at which the cost_benefit_score leads to a replacement over a repair.

Write code to allow for scenario planning based on different values of this propensity score. Demonstrate the performance of this, evaluating cost etc., in the ipynb.

## Visualization

Once you have created a working notebook, I'd like you to move on to creating a helpful web-based visualization of this scenario planning module. The page should generate helpful visuals that show the performance of different repair/replace policies over time, as well as cumulatively. There should be a toggle or slider that allows the user to adjust the propensity score, and the page should either use precomputed statistics or it should recompute statistics on the fly. Feel free to use plotly or any other javascript visulaization tools you deem appropriate. Make this helpful to a technical audience. Show failures over time as well as well as costs. Perhaps allow us to see the fraction of Normal/Moderate/Critical pipes over time. If helpful, include error bars in plots. You should be able to use chrome dev tools to open the page and evaluate if all of the features you implemented are working correctly.

## Process

Takes notes on what you are planning, any issues you encounter, and what you did to overcome issues. I'd suggest keeping a todo list. Perhaps maintain this in a file called process.md.

I'd like you to keep whatever code/artifacts you generate in a git repository, and make commits each time you make edits to anything.

If you want to install any python packages, I'd suggest making a virtual environment. I believe I have virtualenv installed. Take notes on this so I'm aware of what you've done with package management.
