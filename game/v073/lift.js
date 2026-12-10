  // Sawicki–Hubbard–Stronge mean lift curve, compared with free-flight data by Nathan (2008).
  // v is relative to the air (m/s), transverse is omega × v, and R is in metres.
  function meanLiftCoefficient(speed, transverse) {
    if (speed <= 1e-9) return 0;
    const spinRatio = R * length(transverse) / (speed * speed);
    return spinRatio < .1 ? 1.5 * spinRatio : .09 + .6 * spinRatio;
  }
