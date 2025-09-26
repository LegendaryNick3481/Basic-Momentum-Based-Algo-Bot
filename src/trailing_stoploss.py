#[130.1,130.2,130.5,130.3]
trailing = 0.2
trailing_sl = current_price-trailing #100.5-0.2 = 100.3
if (price_buffer[-1] > price_buffer[-2]):
    trailing_sl = price_buffer[-1] - trailing
else:
    if (price_buffer[-1] <= trailing_sl):
        pass # sell