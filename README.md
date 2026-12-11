# FX Invoice Lab

A command-line calculator for comparing a fixed price in your home currency with a foreign-currency invoice hedged by a forward. It includes fees and shows the forward quote at which the two choices cost the same.

## Run the India–UAE example

Requires Python 3.9 or later. No packages to install.

```sh
python3 fx_invoice.py --foreign-amount 100000 --forward-rate 88.44 \
  --fixed-invoice 8870000 --forward-fee 15000 --fixed-fee 4000 \
  --future-spot 93 --home INR
```

In this hypothetical example, the hedged invoice costs INR 8,859,000 and the fixed rupee invoice costs INR 8,874,000. The fixed quote costs INR 15,000 more. At a forward quote of INR 88.59 per dollar, the two options cost the same. The future spot rate is an optional scenario for comparison.

Quote exchange rates in home currency per one unit of foreign currency. For an Indian buyer paying a dollar invoice, enter INR per USD. Use rates and fees for the same payment date. The sample figures are illustrative. The calculator uses the quotes you enter and does not fetch live rates or estimate the cost of collateral or prefunding.

## Compare quotes in a spreadsheet

Run the sample batch and open the resulting CSV in a spreadsheet:

```sh
python3 fx_invoice_batch.py examples/quotes.csv > comparison.csv
```

Use the columns `foreign_amount`, `forward_rate`, and `fixed_invoice` for each quote.
`forward_fee`, `fixed_fee`, and `future_spot` are optional. Other columns, such as
your own quote label, are carried through to the output. Each result is in that row’s
home currency. Compare rows in the same currency if you want to rank them. The output
is unrounded so it can be used for further calculation. The tool runs locally and
does not upload inputs.

If you prefer an installed command, run `python3 -m pip install .` in a virtual
environment, then use `fx-invoice` or `fx-invoice-batch` in place of the script names.

## Run the tests

```sh
python3 -m unittest -v
```

## Contributing

If a calculation doesn't match a quote, share a small example with fictional amounts,
the expected result, and the rate convention you used. Include a test with calculation
changes. Use synthetic data in issues and pull requests.

## License

MIT.
