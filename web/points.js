const originalData = [
    {
        "lat": 28.5,
        "lon": 47.0,
        "value": 439.86,
        "location": "Saudi Arabia"
    },
    {
        "lat": 28.5,
        "lon": 47.75,
        "value": 432.62,
        "location": "Saudi Arabia"
    },
    {
        "lat": 28.5,
        "lon": 48.5,
        "value": 400.96,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 28.5,
        "lon": 49.25,
        "value": 381.16,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 28.5,
        "lon": 50.0,
        "value": 378.95,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 28.5,
        "lon": 50.75,
        "value": 379.41,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 28.5,
        "lon": 51.5,
        "value": 342.52,
        "location": "Iran"
    },
    {
        "lat": 28.5,
        "lon": 52.25,
        "value": 346.34,
        "location": "Iran"
    },
    {
        "lat": 28.5,
        "lon": 53.0,
        "value": NaN,
        "location": "Iran"
    },
    {
        "lat": 28.5,
        "lon": 53.75,
        "value": NaN,
        "location": "Iran"
    },
    {
        "lat": 28.5,
        "lon": 54.5,
        "value": NaN,
        "location": "Iran"
    },
    {
        "lat": 28.5,
        "lon": 55.25,
        "value": NaN,
        "location": "Iran"
    },
    {
        "lat": 27.75,
        "lon": 47.0,
        "value": 444.04,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.75,
        "lon": 47.75,
        "value": 443.42,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.75,
        "lon": 48.5,
        "value": 415.76,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.75,
        "lon": 49.25,
        "value": 399.62,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.75,
        "lon": 50.0,
        "value": 386.6,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.75,
        "lon": 50.75,
        "value": 387.19,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.75,
        "lon": 51.5,
        "value": 346.61,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.75,
        "lon": 52.25,
        "value": NaN,
        "location": "Iran"
    },
    {
        "lat": 27.75,
        "lon": 53.0,
        "value": 342.07,
        "location": "Iran"
    },
    {
        "lat": 27.75,
        "lon": 53.75,
        "value": NaN,
        "location": "Iran"
    },
    {
        "lat": 27.75,
        "lon": 54.5,
        "value": NaN,
        "location": "Iran"
    },
    {
        "lat": 27.75,
        "lon": 55.25,
        "value": NaN,
        "location": "Iran"
    },
    {
        "lat": 27.0,
        "lon": 47.0,
        "value": 445.19,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.0,
        "lon": 47.75,
        "value": 448.48,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.0,
        "lon": 48.5,
        "value": 446.53,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.0,
        "lon": 49.25,
        "value": 420.3,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.0,
        "lon": 50.0,
        "value": 401.67,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.0,
        "lon": 50.75,
        "value": 380.24,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.0,
        "lon": 51.5,
        "value": 353.97,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.0,
        "lon": 52.25,
        "value": 341.12,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.0,
        "lon": 53.0,
        "value": 353.93,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.0,
        "lon": 53.75,
        "value": NaN,
        "location": "Iran"
    },
    {
        "lat": 27.0,
        "lon": 54.5,
        "value": 343.24,
        "location": "Iran"
    },
    {
        "lat": 27.0,
        "lon": 55.25,
        "value": 356.09,
        "location": "Iran"
    },
    {
        "lat": 26.25,
        "lon": 47.0,
        "value": 432.46,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.25,
        "lon": 47.75,
        "value": 442.9,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.25,
        "lon": 48.5,
        "value": 447.77,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.25,
        "lon": 49.25,
        "value": 439.92,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.25,
        "lon": 50.0,
        "value": 420.33,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.25,
        "lon": 50.75,
        "value": 397.88,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.25,
        "lon": 51.5,
        "value": 374.66,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.25,
        "lon": 52.25,
        "value": 364.41,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.25,
        "lon": 53.0,
        "value": 398.57,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.25,
        "lon": 53.75,
        "value": 358.38,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.25,
        "lon": 54.5,
        "value": 353.64,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.25,
        "lon": 55.25,
        "value": 372.71,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.5,
        "lon": 47.0,
        "value": 432.75,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.5,
        "lon": 47.75,
        "value": 436.61,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.5,
        "lon": 48.5,
        "value": 447.68,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.5,
        "lon": 49.25,
        "value": 429.89,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.5,
        "lon": 50.0,
        "value": 410.08,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.5,
        "lon": 50.75,
        "value": 399.79,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.5,
        "lon": 51.5,
        "value": 395.51,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.5,
        "lon": 52.25,
        "value": 412.11,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.5,
        "lon": 53.0,
        "value": 368.03,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.5,
        "lon": 53.75,
        "value": 356.98,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.5,
        "lon": 54.5,
        "value": 367.84,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.5,
        "lon": 55.25,
        "value": 390.83,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.75,
        "lon": 47.0,
        "value": 432.38,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.75,
        "lon": 47.75,
        "value": 439.86,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.75,
        "lon": 48.5,
        "value": 447.54,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.75,
        "lon": 49.25,
        "value": 450.99,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.75,
        "lon": 50.0,
        "value": 426.94,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.75,
        "lon": 50.75,
        "value": 409.29,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.75,
        "lon": 51.5,
        "value": 407.69,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.75,
        "lon": 52.25,
        "value": 391.76,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.75,
        "lon": 53.0,
        "value": 403.03,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.75,
        "lon": 53.75,
        "value": 386.29,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.75,
        "lon": 54.5,
        "value": 381.23,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.75,
        "lon": 55.25,
        "value": 400.19,
        "location": "United Arab Emirates"
    },
    {
        "lat": 24.0,
        "lon": 47.0,
        "value": 426.7,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.0,
        "lon": 47.75,
        "value": 422.56,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.0,
        "lon": 48.5,
        "value": 447.49,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.0,
        "lon": 49.25,
        "value": 458.78,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.0,
        "lon": 50.0,
        "value": 450.65,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.0,
        "lon": 50.75,
        "value": 423.12,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.0,
        "lon": 51.5,
        "value": 416.46,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.0,
        "lon": 52.25,
        "value": 423.92,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.0,
        "lon": 53.0,
        "value": 419.65,
        "location": "United Arab Emirates"
    },
    {
        "lat": 24.0,
        "lon": 53.75,
        "value": 421.53,
        "location": "United Arab Emirates"
    },
    {
        "lat": 24.0,
        "lon": 54.5,
        "value": 409.04,
        "location": "United Arab Emirates"
    },
    {
        "lat": 24.0,
        "lon": 55.25,
        "value": 411.69,
        "location": "United Arab Emirates"
    }
];
const downscaledData = [
    {
        "lat": 28.5,
        "lon": 47.0,
        "value": 415.08,
        "location": "Saudi Arabia"
    },
    {
        "lat": 28.5,
        "lon": 47.25,
        "value": 416.31,
        "location": "Saudi Arabia"
    },
    {
        "lat": 28.5,
        "lon": 47.5,
        "value": 415.49,
        "location": "Saudi Arabia"
    },
    {
        "lat": 28.5,
        "lon": 47.75,
        "value": 413.81,
        "location": "Saudi Arabia"
    },
    {
        "lat": 28.5,
        "lon": 48.0,
        "value": 413.77,
        "location": "Saudi Arabia"
    },
    {
        "lat": 28.5,
        "lon": 48.25,
        "value": 412.76,
        "location": "Saudi Arabia"
    },
    {
        "lat": 28.5,
        "lon": 48.5,
        "value": 405.83,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 28.5,
        "lon": 48.75,
        "value": 409.23,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 28.5,
        "lon": 49.0,
        "value": 393.99,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 28.5,
        "lon": 49.25,
        "value": 392.23,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 28.5,
        "lon": 49.5,
        "value": 387.57,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 28.5,
        "lon": 49.75,
        "value": 382.49,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 28.5,
        "lon": 50.0,
        "value": 381.02,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 28.5,
        "lon": 50.25,
        "value": 375.45,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 28.5,
        "lon": 50.5,
        "value": 374.53,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 28.5,
        "lon": 50.75,
        "value": 373.58,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 28.5,
        "lon": 51.0,
        "value": 369.97,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 28.5,
        "lon": 51.25,
        "value": 362.83,
        "location": "Iran"
    },
    {
        "lat": 28.5,
        "lon": 51.5,
        "value": 356.8,
        "location": "Iran"
    },
    {
        "lat": 28.5,
        "lon": 51.75,
        "value": 356.44,
        "location": "Iran"
    },
    {
        "lat": 28.5,
        "lon": 52.0,
        "value": 346.1,
        "location": "Iran"
    },
    {
        "lat": 28.5,
        "lon": 52.25,
        "value": 344.21,
        "location": "Iran"
    },
    {
        "lat": 28.5,
        "lon": 52.5,
        "value": 343.83,
        "location": "Iran"
    },
    {
        "lat": 28.5,
        "lon": 52.75,
        "value": 344.21,
        "location": "Iran"
    },
    {
        "lat": 28.5,
        "lon": 53.0,
        "value": 344.21,
        "location": "Iran"
    },
    {
        "lat": 28.5,
        "lon": 53.25,
        "value": 344.21,
        "location": "Iran"
    },
    {
        "lat": 28.5,
        "lon": 53.5,
        "value": 342.07,
        "location": "Iran"
    },
    {
        "lat": 28.5,
        "lon": 53.75,
        "value": 342.07,
        "location": "Iran"
    },
    {
        "lat": 28.5,
        "lon": 54.0,
        "value": NaN,
        "location": "Iran"
    },
    {
        "lat": 28.5,
        "lon": 54.25,
        "value": NaN,
        "location": "Iran"
    },
    {
        "lat": 28.5,
        "lon": 54.5,
        "value": NaN,
        "location": "Iran"
    },
    {
        "lat": 28.5,
        "lon": 54.75,
        "value": NaN,
        "location": "Iran"
    },
    {
        "lat": 28.5,
        "lon": 55.0,
        "value": NaN,
        "location": "Iran"
    },
    {
        "lat": 28.5,
        "lon": 55.25,
        "value": 356.09,
        "location": "Iran"
    },
    {
        "lat": 28.25,
        "lon": 47.0,
        "value": 415.25,
        "location": "Saudi Arabia"
    },
    {
        "lat": 28.25,
        "lon": 47.25,
        "value": 415.55,
        "location": "Saudi Arabia"
    },
    {
        "lat": 28.25,
        "lon": 47.5,
        "value": 416.64,
        "location": "Saudi Arabia"
    },
    {
        "lat": 28.25,
        "lon": 47.75,
        "value": 416.08,
        "location": "Saudi Arabia"
    },
    {
        "lat": 28.25,
        "lon": 48.0,
        "value": 414.61,
        "location": "Saudi Arabia"
    },
    {
        "lat": 28.25,
        "lon": 48.25,
        "value": 413.87,
        "location": "Saudi Arabia"
    },
    {
        "lat": 28.25,
        "lon": 48.5,
        "value": 410.77,
        "location": "Saudi Arabia"
    },
    {
        "lat": 28.25,
        "lon": 48.75,
        "value": 408.91,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 28.25,
        "lon": 49.0,
        "value": 395.85,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 28.25,
        "lon": 49.25,
        "value": 395.01,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 28.25,
        "lon": 49.5,
        "value": 387.61,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 28.25,
        "lon": 49.75,
        "value": 383.65,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 28.25,
        "lon": 50.0,
        "value": 382.83,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 28.25,
        "lon": 50.25,
        "value": 375.99,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 28.25,
        "lon": 50.5,
        "value": 375.68,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 28.25,
        "lon": 50.75,
        "value": 375.65,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 28.25,
        "lon": 51.0,
        "value": 370.61,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 28.25,
        "lon": 51.25,
        "value": 363.27,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 28.25,
        "lon": 51.5,
        "value": 355.72,
        "location": "Iran"
    },
    {
        "lat": 28.25,
        "lon": 51.75,
        "value": 355.45,
        "location": "Iran"
    },
    {
        "lat": 28.25,
        "lon": 52.0,
        "value": 346.03,
        "location": "Iran"
    },
    {
        "lat": 28.25,
        "lon": 52.25,
        "value": 343.75,
        "location": "Iran"
    },
    {
        "lat": 28.25,
        "lon": 52.5,
        "value": 343.72,
        "location": "Iran"
    },
    {
        "lat": 28.25,
        "lon": 52.75,
        "value": 344.21,
        "location": "Iran"
    },
    {
        "lat": 28.25,
        "lon": 53.0,
        "value": 344.21,
        "location": "Iran"
    },
    {
        "lat": 28.25,
        "lon": 53.25,
        "value": 344.21,
        "location": "Iran"
    },
    {
        "lat": 28.25,
        "lon": 53.5,
        "value": 342.07,
        "location": "Iran"
    },
    {
        "lat": 28.25,
        "lon": 53.75,
        "value": NaN,
        "location": "Iran"
    },
    {
        "lat": 28.25,
        "lon": 54.0,
        "value": NaN,
        "location": "Iran"
    },
    {
        "lat": 28.25,
        "lon": 54.25,
        "value": NaN,
        "location": "Iran"
    },
    {
        "lat": 28.25,
        "lon": 54.5,
        "value": NaN,
        "location": "Iran"
    },
    {
        "lat": 28.25,
        "lon": 54.75,
        "value": NaN,
        "location": "Iran"
    },
    {
        "lat": 28.25,
        "lon": 55.0,
        "value": 356.09,
        "location": "Iran"
    },
    {
        "lat": 28.25,
        "lon": 55.25,
        "value": 356.09,
        "location": "Iran"
    },
    {
        "lat": 28.0,
        "lon": 47.0,
        "value": 414.87,
        "location": "Saudi Arabia"
    },
    {
        "lat": 28.0,
        "lon": 47.25,
        "value": 415.77,
        "location": "Saudi Arabia"
    },
    {
        "lat": 28.0,
        "lon": 47.5,
        "value": 417.63,
        "location": "Saudi Arabia"
    },
    {
        "lat": 28.0,
        "lon": 47.75,
        "value": 418.19,
        "location": "Saudi Arabia"
    },
    {
        "lat": 28.0,
        "lon": 48.0,
        "value": 416.89,
        "location": "Saudi Arabia"
    },
    {
        "lat": 28.0,
        "lon": 48.25,
        "value": 414.36,
        "location": "Saudi Arabia"
    },
    {
        "lat": 28.0,
        "lon": 48.5,
        "value": 410.3,
        "location": "Saudi Arabia"
    },
    {
        "lat": 28.0,
        "lon": 48.75,
        "value": 414.2,
        "location": "Saudi Arabia"
    },
    {
        "lat": 28.0,
        "lon": 49.0,
        "value": 398.27,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 28.0,
        "lon": 49.25,
        "value": 395.83,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 28.0,
        "lon": 49.5,
        "value": 403.65,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 28.0,
        "lon": 49.75,
        "value": 390.72,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 28.0,
        "lon": 50.0,
        "value": 383.19,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 28.0,
        "lon": 50.25,
        "value": 392.89,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 28.0,
        "lon": 50.5,
        "value": 376.93,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 28.0,
        "lon": 50.75,
        "value": 377.8,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 28.0,
        "lon": 51.0,
        "value": 380.88,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 28.0,
        "lon": 51.25,
        "value": 363.22,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 28.0,
        "lon": 51.5,
        "value": 364.14,
        "location": "Iran"
    },
    {
        "lat": 28.0,
        "lon": 51.75,
        "value": 349.32,
        "location": "Iran"
    },
    {
        "lat": 28.0,
        "lon": 52.0,
        "value": 344.75,
        "location": "Iran"
    },
    {
        "lat": 28.0,
        "lon": 52.25,
        "value": 345.07,
        "location": "Iran"
    },
    {
        "lat": 28.0,
        "lon": 52.5,
        "value": 345.41,
        "location": "Iran"
    },
    {
        "lat": 28.0,
        "lon": 52.75,
        "value": 344.21,
        "location": "Iran"
    },
    {
        "lat": 28.0,
        "lon": 53.0,
        "value": 342.07,
        "location": "Iran"
    },
    {
        "lat": 28.0,
        "lon": 53.25,
        "value": 342.07,
        "location": "Iran"
    },
    {
        "lat": 28.0,
        "lon": 53.5,
        "value": 342.07,
        "location": "Iran"
    },
    {
        "lat": 28.0,
        "lon": 53.75,
        "value": 342.07,
        "location": "Iran"
    },
    {
        "lat": 28.0,
        "lon": 54.0,
        "value": NaN,
        "location": "Iran"
    },
    {
        "lat": 28.0,
        "lon": 54.25,
        "value": NaN,
        "location": "Iran"
    },
    {
        "lat": 28.0,
        "lon": 54.5,
        "value": NaN,
        "location": "Iran"
    },
    {
        "lat": 28.0,
        "lon": 54.75,
        "value": 343.24,
        "location": "Iran"
    },
    {
        "lat": 28.0,
        "lon": 55.0,
        "value": 356.09,
        "location": "Iran"
    },
    {
        "lat": 28.0,
        "lon": 55.25,
        "value": 356.09,
        "location": "Iran"
    },
    {
        "lat": 27.75,
        "lon": 47.0,
        "value": 413.26,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.75,
        "lon": 47.25,
        "value": 415.77,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.75,
        "lon": 47.5,
        "value": 418.84,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.75,
        "lon": 47.75,
        "value": 424.3,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.75,
        "lon": 48.0,
        "value": 419.58,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.75,
        "lon": 48.25,
        "value": 412.96,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.75,
        "lon": 48.5,
        "value": 404.97,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.75,
        "lon": 48.75,
        "value": 413.66,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.75,
        "lon": 49.0,
        "value": 399.1,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.75,
        "lon": 49.25,
        "value": 397.78,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.75,
        "lon": 49.5,
        "value": 401.23,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.75,
        "lon": 49.75,
        "value": 391.13,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.75,
        "lon": 50.0,
        "value": 391.77,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.75,
        "lon": 50.25,
        "value": 388.3,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.75,
        "lon": 50.5,
        "value": 377.56,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.75,
        "lon": 50.75,
        "value": 379.8,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.75,
        "lon": 51.0,
        "value": 373.78,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.75,
        "lon": 51.25,
        "value": 371.75,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.75,
        "lon": 51.5,
        "value": 355.13,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.75,
        "lon": 51.75,
        "value": 348.13,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.75,
        "lon": 52.0,
        "value": 344.73,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.75,
        "lon": 52.25,
        "value": 345.29,
        "location": "Iran"
    },
    {
        "lat": 27.75,
        "lon": 52.5,
        "value": 345.57,
        "location": "Iran"
    },
    {
        "lat": 27.75,
        "lon": 52.75,
        "value": 344.26,
        "location": "Iran"
    },
    {
        "lat": 27.75,
        "lon": 53.0,
        "value": 342.07,
        "location": "Iran"
    },
    {
        "lat": 27.75,
        "lon": 53.25,
        "value": 344.92,
        "location": "Iran"
    },
    {
        "lat": 27.75,
        "lon": 53.5,
        "value": 346.3,
        "location": "Iran"
    },
    {
        "lat": 27.75,
        "lon": 53.75,
        "value": 342.07,
        "location": "Iran"
    },
    {
        "lat": 27.75,
        "lon": 54.0,
        "value": 343.24,
        "location": "Iran"
    },
    {
        "lat": 27.75,
        "lon": 54.25,
        "value": 343.24,
        "location": "Iran"
    },
    {
        "lat": 27.75,
        "lon": 54.5,
        "value": 343.24,
        "location": "Iran"
    },
    {
        "lat": 27.75,
        "lon": 54.75,
        "value": 352.87,
        "location": "Iran"
    },
    {
        "lat": 27.75,
        "lon": 55.0,
        "value": 352.87,
        "location": "Iran"
    },
    {
        "lat": 27.75,
        "lon": 55.25,
        "value": 352.87,
        "location": "Iran"
    },
    {
        "lat": 27.5,
        "lon": 47.0,
        "value": 415.98,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.5,
        "lon": 47.25,
        "value": 417.33,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.5,
        "lon": 47.5,
        "value": 419.28,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.5,
        "lon": 47.75,
        "value": 420.58,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.5,
        "lon": 48.0,
        "value": 418.92,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.5,
        "lon": 48.25,
        "value": 418.21,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.5,
        "lon": 48.5,
        "value": 414.95,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.5,
        "lon": 48.75,
        "value": 414.83,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.5,
        "lon": 49.0,
        "value": 415.82,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.5,
        "lon": 49.25,
        "value": 414.6,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.5,
        "lon": 49.5,
        "value": 401.6,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.5,
        "lon": 49.75,
        "value": 404.09,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.5,
        "lon": 50.0,
        "value": 403.51,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.5,
        "lon": 50.25,
        "value": 391.45,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.5,
        "lon": 50.5,
        "value": 389.22,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.5,
        "lon": 50.75,
        "value": 388.55,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.5,
        "lon": 51.0,
        "value": 377.5,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.5,
        "lon": 51.25,
        "value": 372.37,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.5,
        "lon": 51.5,
        "value": 357.02,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.5,
        "lon": 51.75,
        "value": 348.97,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.5,
        "lon": 52.0,
        "value": 349.4,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.5,
        "lon": 52.25,
        "value": 349.54,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.5,
        "lon": 52.5,
        "value": 346.11,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.5,
        "lon": 52.75,
        "value": 345.37,
        "location": "Iran"
    },
    {
        "lat": 27.5,
        "lon": 53.0,
        "value": 345.26,
        "location": "Iran"
    },
    {
        "lat": 27.5,
        "lon": 53.25,
        "value": 346.67,
        "location": "Iran"
    },
    {
        "lat": 27.5,
        "lon": 53.5,
        "value": 347.31,
        "location": "Iran"
    },
    {
        "lat": 27.5,
        "lon": 53.75,
        "value": 347.61,
        "location": "Iran"
    },
    {
        "lat": 27.5,
        "lon": 54.0,
        "value": 342.66,
        "location": "Iran"
    },
    {
        "lat": 27.5,
        "lon": 54.25,
        "value": 343.24,
        "location": "Iran"
    },
    {
        "lat": 27.5,
        "lon": 54.5,
        "value": 352.87,
        "location": "Iran"
    },
    {
        "lat": 27.5,
        "lon": 54.75,
        "value": 352.87,
        "location": "Iran"
    },
    {
        "lat": 27.5,
        "lon": 55.0,
        "value": 352.87,
        "location": "Iran"
    },
    {
        "lat": 27.5,
        "lon": 55.25,
        "value": 352.87,
        "location": "Iran"
    },
    {
        "lat": 27.25,
        "lon": 47.0,
        "value": 415.79,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.25,
        "lon": 47.25,
        "value": 417.14,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.25,
        "lon": 47.5,
        "value": 419.7,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.25,
        "lon": 47.75,
        "value": 420.96,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.25,
        "lon": 48.0,
        "value": 419.97,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.25,
        "lon": 48.25,
        "value": 418.45,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.25,
        "lon": 48.5,
        "value": 418.99,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.25,
        "lon": 48.75,
        "value": 418.43,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.25,
        "lon": 49.0,
        "value": 413.46,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.25,
        "lon": 49.25,
        "value": 414.55,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.25,
        "lon": 49.5,
        "value": 416.17,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.25,
        "lon": 49.75,
        "value": 403.06,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.25,
        "lon": 50.0,
        "value": 403.25,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.25,
        "lon": 50.25,
        "value": 407.21,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.25,
        "lon": 50.5,
        "value": 390.5,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.25,
        "lon": 50.75,
        "value": 387.23,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.25,
        "lon": 51.0,
        "value": 390.83,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.25,
        "lon": 51.25,
        "value": 376.05,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.25,
        "lon": 51.5,
        "value": 371.84,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.25,
        "lon": 51.75,
        "value": 368.79,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.25,
        "lon": 52.0,
        "value": 350.4,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.25,
        "lon": 52.25,
        "value": 350.23,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.25,
        "lon": 52.5,
        "value": 361.61,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.25,
        "lon": 52.75,
        "value": 353.82,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.25,
        "lon": 53.0,
        "value": 348.44,
        "location": "Iran"
    },
    {
        "lat": 27.25,
        "lon": 53.25,
        "value": 347.91,
        "location": "Iran"
    },
    {
        "lat": 27.25,
        "lon": 53.5,
        "value": 345.97,
        "location": "Iran"
    },
    {
        "lat": 27.25,
        "lon": 53.75,
        "value": 348.58,
        "location": "Iran"
    },
    {
        "lat": 27.25,
        "lon": 54.0,
        "value": 350.81,
        "location": "Iran"
    },
    {
        "lat": 27.25,
        "lon": 54.25,
        "value": 348.44,
        "location": "Iran"
    },
    {
        "lat": 27.25,
        "lon": 54.5,
        "value": 352.87,
        "location": "Iran"
    },
    {
        "lat": 27.25,
        "lon": 54.75,
        "value": 352.87,
        "location": "Iran"
    },
    {
        "lat": 27.25,
        "lon": 55.0,
        "value": 364.77,
        "location": "Iran"
    },
    {
        "lat": 27.25,
        "lon": 55.25,
        "value": 364.77,
        "location": "Iran"
    },
    {
        "lat": 27.0,
        "lon": 47.0,
        "value": 414.09,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.0,
        "lon": 47.25,
        "value": 416.34,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.0,
        "lon": 47.5,
        "value": 418.9,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.0,
        "lon": 47.75,
        "value": 423.99,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.0,
        "lon": 48.0,
        "value": 420.95,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.0,
        "lon": 48.25,
        "value": 420.35,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.0,
        "lon": 48.5,
        "value": 423.96,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.0,
        "lon": 48.75,
        "value": 417.55,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.0,
        "lon": 49.0,
        "value": 414.22,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.0,
        "lon": 49.25,
        "value": 409.02,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.0,
        "lon": 49.5,
        "value": 416.5,
        "location": "Saudi Arabia"
    },
    {
        "lat": 27.0,
        "lon": 49.75,
        "value": 414.61,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.0,
        "lon": 50.0,
        "value": 400.5,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.0,
        "lon": 50.25,
        "value": 400.99,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.0,
        "lon": 50.5,
        "value": 390.71,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.0,
        "lon": 50.75,
        "value": 390.13,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.0,
        "lon": 51.0,
        "value": 389.87,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.0,
        "lon": 51.25,
        "value": 376.15,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.0,
        "lon": 51.5,
        "value": 374.71,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.0,
        "lon": 51.75,
        "value": 364.92,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.0,
        "lon": 52.0,
        "value": 364.46,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.0,
        "lon": 52.25,
        "value": 359.2,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.0,
        "lon": 52.5,
        "value": 362.68,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.0,
        "lon": 52.75,
        "value": 362.88,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.0,
        "lon": 53.0,
        "value": 353.93,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.0,
        "lon": 53.25,
        "value": 360.0,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 27.0,
        "lon": 53.5,
        "value": 366.54,
        "location": "Iran"
    },
    {
        "lat": 27.0,
        "lon": 53.75,
        "value": 349.7,
        "location": "Iran"
    },
    {
        "lat": 27.0,
        "lon": 54.0,
        "value": 351.75,
        "location": "Iran"
    },
    {
        "lat": 27.0,
        "lon": 54.25,
        "value": 351.75,
        "location": "Iran"
    },
    {
        "lat": 27.0,
        "lon": 54.5,
        "value": 353.03,
        "location": "Iran"
    },
    {
        "lat": 27.0,
        "lon": 54.75,
        "value": 363.76,
        "location": "Iran"
    },
    {
        "lat": 27.0,
        "lon": 55.0,
        "value": 363.76,
        "location": "Iran"
    },
    {
        "lat": 27.0,
        "lon": 55.25,
        "value": 363.76,
        "location": "Iran"
    },
    {
        "lat": 26.75,
        "lon": 47.0,
        "value": 414.91,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.75,
        "lon": 47.25,
        "value": 416.19,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.75,
        "lon": 47.5,
        "value": 416.93,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.75,
        "lon": 47.75,
        "value": 419.14,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.75,
        "lon": 48.0,
        "value": 420.06,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.75,
        "lon": 48.25,
        "value": 420.75,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.75,
        "lon": 48.5,
        "value": 420.75,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.75,
        "lon": 48.75,
        "value": 418.35,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.75,
        "lon": 49.0,
        "value": 417.45,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.75,
        "lon": 49.25,
        "value": 414.81,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.75,
        "lon": 49.5,
        "value": 416.85,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.75,
        "lon": 49.75,
        "value": 416.22,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.75,
        "lon": 50.0,
        "value": 414.95,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.75,
        "lon": 50.25,
        "value": 404.0,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.75,
        "lon": 50.5,
        "value": 398.99,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.75,
        "lon": 50.75,
        "value": 397.51,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.75,
        "lon": 51.0,
        "value": 390.98,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.75,
        "lon": 51.25,
        "value": 387.35,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.75,
        "lon": 51.5,
        "value": 373.79,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.75,
        "lon": 51.75,
        "value": 365.36,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.75,
        "lon": 52.0,
        "value": 364.4,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.75,
        "lon": 52.25,
        "value": 363.42,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.75,
        "lon": 52.5,
        "value": 360.74,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.75,
        "lon": 52.75,
        "value": 363.81,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.75,
        "lon": 53.0,
        "value": 363.92,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.75,
        "lon": 53.25,
        "value": 364.46,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.75,
        "lon": 53.5,
        "value": 355.7,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.75,
        "lon": 53.75,
        "value": 351.18,
        "location": "Iran"
    },
    {
        "lat": 26.75,
        "lon": 54.0,
        "value": 351.23,
        "location": "Iran"
    },
    {
        "lat": 26.75,
        "lon": 54.25,
        "value": 353.92,
        "location": "Iran"
    },
    {
        "lat": 26.75,
        "lon": 54.5,
        "value": 353.92,
        "location": "Iran"
    },
    {
        "lat": 26.75,
        "lon": 54.75,
        "value": 363.76,
        "location": "Iran"
    },
    {
        "lat": 26.75,
        "lon": 55.0,
        "value": 363.76,
        "location": "Iran"
    },
    {
        "lat": 26.75,
        "lon": 55.25,
        "value": 363.76,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.5,
        "lon": 47.0,
        "value": 411.26,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.5,
        "lon": 47.25,
        "value": 413.4,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.5,
        "lon": 47.5,
        "value": 415.33,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.5,
        "lon": 47.75,
        "value": 415.5,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.5,
        "lon": 48.0,
        "value": 417.69,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.5,
        "lon": 48.25,
        "value": 418.61,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.5,
        "lon": 48.5,
        "value": 418.96,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.5,
        "lon": 48.75,
        "value": 418.78,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.5,
        "lon": 49.0,
        "value": 417.9,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.5,
        "lon": 49.25,
        "value": 417.61,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.5,
        "lon": 49.5,
        "value": 417.14,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.5,
        "lon": 49.75,
        "value": 416.77,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.5,
        "lon": 50.0,
        "value": 414.62,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.5,
        "lon": 50.25,
        "value": 400.28,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.5,
        "lon": 50.5,
        "value": 398.14,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.5,
        "lon": 50.75,
        "value": 396.39,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.5,
        "lon": 51.0,
        "value": 399.68,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.5,
        "lon": 51.25,
        "value": 386.99,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.5,
        "lon": 51.5,
        "value": 388.0,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.5,
        "lon": 51.75,
        "value": 375.86,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.5,
        "lon": 52.0,
        "value": 364.44,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.5,
        "lon": 52.25,
        "value": 362.91,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.5,
        "lon": 52.5,
        "value": 363.55,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.5,
        "lon": 52.75,
        "value": 367.14,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.5,
        "lon": 53.0,
        "value": 365.79,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.5,
        "lon": 53.25,
        "value": 365.27,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.5,
        "lon": 53.5,
        "value": 361.45,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.5,
        "lon": 53.75,
        "value": 354.97,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.5,
        "lon": 54.0,
        "value": 355.17,
        "location": "Iran"
    },
    {
        "lat": 26.5,
        "lon": 54.25,
        "value": 365.72,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.5,
        "lon": 54.5,
        "value": 363.31,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.5,
        "lon": 54.75,
        "value": 363.31,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.5,
        "lon": 55.0,
        "value": 377.15,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.5,
        "lon": 55.25,
        "value": 377.05,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.25,
        "lon": 47.0,
        "value": 405.71,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.25,
        "lon": 47.25,
        "value": 411.82,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.25,
        "lon": 47.5,
        "value": 412.84,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.25,
        "lon": 47.75,
        "value": 412.24,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.25,
        "lon": 48.0,
        "value": 416.99,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.25,
        "lon": 48.25,
        "value": 420.22,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.25,
        "lon": 48.5,
        "value": 422.8,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.25,
        "lon": 48.75,
        "value": 420.14,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.25,
        "lon": 49.0,
        "value": 417.97,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.25,
        "lon": 49.25,
        "value": 424.27,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.25,
        "lon": 49.5,
        "value": 421.35,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.25,
        "lon": 49.75,
        "value": 417.19,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.25,
        "lon": 50.0,
        "value": 415.11,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.25,
        "lon": 50.25,
        "value": 402.9,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.25,
        "lon": 50.5,
        "value": 396.23,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.25,
        "lon": 50.75,
        "value": 392.82,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.25,
        "lon": 51.0,
        "value": 387.0,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.25,
        "lon": 51.25,
        "value": 388.29,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.25,
        "lon": 51.5,
        "value": 386.24,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.25,
        "lon": 51.75,
        "value": 400.25,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.25,
        "lon": 52.0,
        "value": 404.2,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.25,
        "lon": 52.25,
        "value": 403.46,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.25,
        "lon": 52.5,
        "value": 401.75,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.25,
        "lon": 52.75,
        "value": 401.66,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.25,
        "lon": 53.0,
        "value": 368.58,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.25,
        "lon": 53.25,
        "value": 367.41,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.25,
        "lon": 53.5,
        "value": 361.65,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.25,
        "lon": 53.75,
        "value": 354.11,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.25,
        "lon": 54.0,
        "value": 353.26,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.25,
        "lon": 54.25,
        "value": 364.4,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.25,
        "lon": 54.5,
        "value": 364.82,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.25,
        "lon": 54.75,
        "value": 362.88,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.25,
        "lon": 55.0,
        "value": 377.12,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.25,
        "lon": 55.25,
        "value": 376.69,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.0,
        "lon": 47.0,
        "value": 409.62,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.0,
        "lon": 47.25,
        "value": 411.43,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.0,
        "lon": 47.5,
        "value": 411.51,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.0,
        "lon": 47.75,
        "value": 413.35,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.0,
        "lon": 48.0,
        "value": 415.82,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.0,
        "lon": 48.25,
        "value": 418.05,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.0,
        "lon": 48.5,
        "value": 419.49,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.0,
        "lon": 48.75,
        "value": 418.73,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.0,
        "lon": 49.0,
        "value": 417.06,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.0,
        "lon": 49.25,
        "value": 416.42,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.0,
        "lon": 49.5,
        "value": 416.96,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.0,
        "lon": 49.75,
        "value": 414.06,
        "location": "Saudi Arabia"
    },
    {
        "lat": 26.0,
        "lon": 50.0,
        "value": 410.8,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.0,
        "lon": 50.25,
        "value": 399.62,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.0,
        "lon": 50.5,
        "value": 396.4,
        "location": "Bahrain"
    },
    {
        "lat": 26.0,
        "lon": 50.75,
        "value": 393.31,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.0,
        "lon": 51.0,
        "value": 387.85,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.0,
        "lon": 51.25,
        "value": 387.03,
        "location": "Qatar"
    },
    {
        "lat": 26.0,
        "lon": 51.5,
        "value": 400.47,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.0,
        "lon": 51.75,
        "value": 400.95,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.0,
        "lon": 52.0,
        "value": 401.03,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.0,
        "lon": 52.25,
        "value": 400.53,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.0,
        "lon": 52.5,
        "value": 400.06,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.0,
        "lon": 52.75,
        "value": 401.69,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.0,
        "lon": 53.0,
        "value": 401.0,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.0,
        "lon": 53.25,
        "value": 363.72,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.0,
        "lon": 53.5,
        "value": 361.23,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.0,
        "lon": 53.75,
        "value": 360.51,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.0,
        "lon": 54.0,
        "value": 363.08,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.0,
        "lon": 54.25,
        "value": 360.9,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.0,
        "lon": 54.5,
        "value": 363.24,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.0,
        "lon": 54.75,
        "value": 372.87,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.0,
        "lon": 55.0,
        "value": 373.26,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 26.0,
        "lon": 55.25,
        "value": 374.05,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.75,
        "lon": 47.0,
        "value": 407.35,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.75,
        "lon": 47.25,
        "value": 409.32,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.75,
        "lon": 47.5,
        "value": 409.91,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.75,
        "lon": 47.75,
        "value": 410.88,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.75,
        "lon": 48.0,
        "value": 414.82,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.75,
        "lon": 48.25,
        "value": 418.88,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.75,
        "lon": 48.5,
        "value": 417.98,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.75,
        "lon": 48.75,
        "value": 416.74,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.75,
        "lon": 49.0,
        "value": 414.89,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.75,
        "lon": 49.25,
        "value": 412.07,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.75,
        "lon": 49.5,
        "value": 411.43,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.75,
        "lon": 49.75,
        "value": 410.55,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.75,
        "lon": 50.0,
        "value": 409.88,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.75,
        "lon": 50.25,
        "value": 402.2,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.75,
        "lon": 50.5,
        "value": 394.43,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.75,
        "lon": 50.75,
        "value": 393.7,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.75,
        "lon": 51.0,
        "value": 388.37,
        "location": "Qatar"
    },
    {
        "lat": 25.75,
        "lon": 51.25,
        "value": 398.44,
        "location": "Qatar"
    },
    {
        "lat": 25.75,
        "lon": 51.5,
        "value": 398.64,
        "location": "Qatar"
    },
    {
        "lat": 25.75,
        "lon": 51.75,
        "value": 400.91,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.75,
        "lon": 52.0,
        "value": 398.84,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.75,
        "lon": 52.25,
        "value": 398.47,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.75,
        "lon": 52.5,
        "value": 398.95,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.75,
        "lon": 52.75,
        "value": 400.09,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.75,
        "lon": 53.0,
        "value": 401.09,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.75,
        "lon": 53.25,
        "value": 401.07,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.75,
        "lon": 53.5,
        "value": 363.77,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.75,
        "lon": 53.75,
        "value": 362.92,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.75,
        "lon": 54.0,
        "value": 362.37,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.75,
        "lon": 54.25,
        "value": 372.12,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.75,
        "lon": 54.5,
        "value": 370.06,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.75,
        "lon": 54.75,
        "value": 371.63,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.75,
        "lon": 55.0,
        "value": 390.14,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.75,
        "lon": 55.25,
        "value": 390.01,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.5,
        "lon": 47.0,
        "value": 401.44,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.5,
        "lon": 47.25,
        "value": 407.35,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.5,
        "lon": 47.5,
        "value": 410.41,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.5,
        "lon": 47.75,
        "value": 407.61,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.5,
        "lon": 48.0,
        "value": 413.65,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.5,
        "lon": 48.25,
        "value": 417.14,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.5,
        "lon": 48.5,
        "value": 421.86,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.5,
        "lon": 48.75,
        "value": 415.77,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.5,
        "lon": 49.0,
        "value": 413.08,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.5,
        "lon": 49.25,
        "value": 401.69,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.5,
        "lon": 49.5,
        "value": 410.64,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.5,
        "lon": 49.75,
        "value": 410.22,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.5,
        "lon": 50.0,
        "value": 399.4,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.5,
        "lon": 50.25,
        "value": 402.26,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.5,
        "lon": 50.5,
        "value": 393.55,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.5,
        "lon": 50.75,
        "value": 384.98,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.5,
        "lon": 51.0,
        "value": 388.95,
        "location": "Qatar"
    },
    {
        "lat": 25.5,
        "lon": 51.25,
        "value": 387.11,
        "location": "Qatar"
    },
    {
        "lat": 25.5,
        "lon": 51.5,
        "value": 398.26,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.5,
        "lon": 51.75,
        "value": 401.6,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.5,
        "lon": 52.0,
        "value": 396.31,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.5,
        "lon": 52.25,
        "value": 395.81,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.5,
        "lon": 52.5,
        "value": 395.3,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.5,
        "lon": 52.75,
        "value": 401.16,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.5,
        "lon": 53.0,
        "value": 398.74,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.5,
        "lon": 53.25,
        "value": 385.38,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.5,
        "lon": 53.5,
        "value": 377.46,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.5,
        "lon": 53.75,
        "value": 374.77,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.5,
        "lon": 54.0,
        "value": 380.27,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.5,
        "lon": 54.25,
        "value": 374.06,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.5,
        "lon": 54.5,
        "value": 371.05,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.5,
        "lon": 54.75,
        "value": 373.42,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.5,
        "lon": 55.0,
        "value": 390.17,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.5,
        "lon": 55.25,
        "value": 388.83,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.25,
        "lon": 47.0,
        "value": 406.74,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.25,
        "lon": 47.25,
        "value": 408.35,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.25,
        "lon": 47.5,
        "value": 409.0,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.25,
        "lon": 47.75,
        "value": 410.56,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.25,
        "lon": 48.0,
        "value": 414.19,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.25,
        "lon": 48.25,
        "value": 419.12,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.25,
        "lon": 48.5,
        "value": 420.51,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.25,
        "lon": 48.75,
        "value": 419.59,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.25,
        "lon": 49.0,
        "value": 415.54,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.25,
        "lon": 49.25,
        "value": 415.88,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.25,
        "lon": 49.5,
        "value": 412.98,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.25,
        "lon": 49.75,
        "value": 412.77,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.25,
        "lon": 50.0,
        "value": 409.83,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.25,
        "lon": 50.25,
        "value": 404.72,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.25,
        "lon": 50.5,
        "value": 401.63,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.25,
        "lon": 50.75,
        "value": 400.32,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.25,
        "lon": 51.0,
        "value": 389.5,
        "location": "Qatar"
    },
    {
        "lat": 25.25,
        "lon": 51.25,
        "value": 388.74,
        "location": "Qatar"
    },
    {
        "lat": 25.25,
        "lon": 51.5,
        "value": 396.07,
        "location": "Qatar"
    },
    {
        "lat": 25.25,
        "lon": 51.75,
        "value": 396.88,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.25,
        "lon": 52.0,
        "value": 395.13,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.25,
        "lon": 52.25,
        "value": 394.48,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.25,
        "lon": 52.5,
        "value": 394.73,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.25,
        "lon": 52.75,
        "value": 394.24,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.25,
        "lon": 53.0,
        "value": 392.45,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.25,
        "lon": 53.25,
        "value": 381.91,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.25,
        "lon": 53.5,
        "value": 380.5,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.25,
        "lon": 53.75,
        "value": 379.57,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.25,
        "lon": 54.0,
        "value": 373.58,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.25,
        "lon": 54.25,
        "value": 376.76,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.25,
        "lon": 54.5,
        "value": 375.58,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.25,
        "lon": 54.75,
        "value": 387.25,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.25,
        "lon": 55.0,
        "value": 387.83,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.25,
        "lon": 55.25,
        "value": 388.26,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.0,
        "lon": 47.0,
        "value": 407.3,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.0,
        "lon": 47.25,
        "value": 409.31,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.0,
        "lon": 47.5,
        "value": 411.62,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.0,
        "lon": 47.75,
        "value": 409.92,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.0,
        "lon": 48.0,
        "value": 414.86,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.0,
        "lon": 48.25,
        "value": 418.33,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.0,
        "lon": 48.5,
        "value": 420.16,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.0,
        "lon": 48.75,
        "value": 420.95,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.0,
        "lon": 49.0,
        "value": 420.83,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.0,
        "lon": 49.25,
        "value": 421.99,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.0,
        "lon": 49.5,
        "value": 419.67,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.0,
        "lon": 49.75,
        "value": 414.69,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.0,
        "lon": 50.0,
        "value": 410.02,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.0,
        "lon": 50.25,
        "value": 411.68,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.0,
        "lon": 50.5,
        "value": 401.01,
        "location": "Saudi Arabia"
    },
    {
        "lat": 25.0,
        "lon": 50.75,
        "value": 401.01,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.0,
        "lon": 51.0,
        "value": 405.02,
        "location": "Qatar"
    },
    {
        "lat": 25.0,
        "lon": 51.25,
        "value": 388.41,
        "location": "Qatar"
    },
    {
        "lat": 25.0,
        "lon": 51.5,
        "value": 394.57,
        "location": "Qatar"
    },
    {
        "lat": 25.0,
        "lon": 51.75,
        "value": 397.28,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.0,
        "lon": 52.0,
        "value": 396.52,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.0,
        "lon": 52.25,
        "value": 393.93,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.0,
        "lon": 52.5,
        "value": 393.24,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.0,
        "lon": 52.75,
        "value": 392.74,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.0,
        "lon": 53.0,
        "value": 392.02,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.0,
        "lon": 53.25,
        "value": 378.58,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.0,
        "lon": 53.5,
        "value": 378.58,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.0,
        "lon": 53.75,
        "value": 379.93,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.0,
        "lon": 54.0,
        "value": 379.92,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.0,
        "lon": 54.25,
        "value": 387.79,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.0,
        "lon": 54.5,
        "value": 387.84,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.0,
        "lon": 54.75,
        "value": 387.8,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.0,
        "lon": 55.0,
        "value": 391.78,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 25.0,
        "lon": 55.25,
        "value": 391.81,
        "location": "United Arab Emirates"
    },
    {
        "lat": 24.75,
        "lon": 47.0,
        "value": 402.87,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.75,
        "lon": 47.25,
        "value": 407.66,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.75,
        "lon": 47.5,
        "value": 410.78,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.75,
        "lon": 47.75,
        "value": 407.19,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.75,
        "lon": 48.0,
        "value": 414.11,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.75,
        "lon": 48.25,
        "value": 418.33,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.75,
        "lon": 48.5,
        "value": 420.56,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.75,
        "lon": 48.75,
        "value": 421.94,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.75,
        "lon": 49.0,
        "value": 422.77,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.75,
        "lon": 49.25,
        "value": 431.06,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.75,
        "lon": 49.5,
        "value": 423.3,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.75,
        "lon": 49.75,
        "value": 417.04,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.75,
        "lon": 50.0,
        "value": 404.48,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.75,
        "lon": 50.25,
        "value": 410.32,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.75,
        "lon": 50.5,
        "value": 401.55,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.75,
        "lon": 50.75,
        "value": 397.14,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.75,
        "lon": 51.0,
        "value": 398.04,
        "location": "Qatar"
    },
    {
        "lat": 24.75,
        "lon": 51.25,
        "value": 397.1,
        "location": "Qatar"
    },
    {
        "lat": 24.75,
        "lon": 51.5,
        "value": 390.61,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.75,
        "lon": 51.75,
        "value": 397.85,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.75,
        "lon": 52.0,
        "value": 401.63,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.75,
        "lon": 52.25,
        "value": 397.19,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.75,
        "lon": 52.5,
        "value": 400.61,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.75,
        "lon": 52.75,
        "value": 399.86,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.75,
        "lon": 53.0,
        "value": 391.35,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.75,
        "lon": 53.25,
        "value": 397.07,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.75,
        "lon": 53.5,
        "value": 401.5,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.75,
        "lon": 53.75,
        "value": 396.71,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.75,
        "lon": 54.0,
        "value": 402.25,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.75,
        "lon": 54.25,
        "value": 395.86,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.75,
        "lon": 54.5,
        "value": 390.46,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.75,
        "lon": 54.75,
        "value": 393.84,
        "location": "United Arab Emirates"
    },
    {
        "lat": 24.75,
        "lon": 55.0,
        "value": 392.28,
        "location": "United Arab Emirates"
    },
    {
        "lat": 24.75,
        "lon": 55.25,
        "value": 391.11,
        "location": "United Arab Emirates"
    },
    {
        "lat": 24.5,
        "lon": 47.0,
        "value": 408.66,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.5,
        "lon": 47.25,
        "value": 410.05,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.5,
        "lon": 47.5,
        "value": 410.1,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.5,
        "lon": 47.75,
        "value": 409.47,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.5,
        "lon": 48.0,
        "value": 414.61,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.5,
        "lon": 48.25,
        "value": 417.52,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.5,
        "lon": 48.5,
        "value": 420.83,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.5,
        "lon": 48.75,
        "value": 422.65,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.5,
        "lon": 49.0,
        "value": 425.6,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.5,
        "lon": 49.25,
        "value": 426.3,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.5,
        "lon": 49.5,
        "value": 424.81,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.5,
        "lon": 49.75,
        "value": 420.83,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.5,
        "lon": 50.0,
        "value": 416.77,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.5,
        "lon": 50.25,
        "value": 414.43,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.5,
        "lon": 50.5,
        "value": 412.9,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.5,
        "lon": 50.75,
        "value": 410.47,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.5,
        "lon": 51.0,
        "value": 403.01,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.5,
        "lon": 51.25,
        "value": 398.04,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.5,
        "lon": 51.5,
        "value": 395.87,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.5,
        "lon": 51.75,
        "value": 396.04,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.5,
        "lon": 52.0,
        "value": 398.62,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.5,
        "lon": 52.25,
        "value": 393.33,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.5,
        "lon": 52.5,
        "value": 400.34,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.5,
        "lon": 52.75,
        "value": 395.83,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.5,
        "lon": 53.0,
        "value": 394.37,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.5,
        "lon": 53.25,
        "value": 399.14,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.5,
        "lon": 53.5,
        "value": 399.66,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.5,
        "lon": 53.75,
        "value": 397.3,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.5,
        "lon": 54.0,
        "value": 397.87,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.5,
        "lon": 54.25,
        "value": 397.37,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.5,
        "lon": 54.5,
        "value": 393.94,
        "location": "United Arab Emirates"
    },
    {
        "lat": 24.5,
        "lon": 54.75,
        "value": 392.85,
        "location": "United Arab Emirates"
    },
    {
        "lat": 24.5,
        "lon": 55.0,
        "value": 392.72,
        "location": "United Arab Emirates"
    },
    {
        "lat": 24.5,
        "lon": 55.25,
        "value": 392.45,
        "location": "United Arab Emirates"
    },
    {
        "lat": 24.25,
        "lon": 47.0,
        "value": 407.23,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.25,
        "lon": 47.25,
        "value": 408.4,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.25,
        "lon": 47.5,
        "value": 409.47,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.25,
        "lon": 47.75,
        "value": 410.34,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.25,
        "lon": 48.0,
        "value": 413.76,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.25,
        "lon": 48.25,
        "value": 417.19,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.25,
        "lon": 48.5,
        "value": 419.94,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.25,
        "lon": 48.75,
        "value": 423.37,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.25,
        "lon": 49.0,
        "value": 427.91,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.25,
        "lon": 49.25,
        "value": 430.27,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.25,
        "lon": 49.5,
        "value": 427.11,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.25,
        "lon": 49.75,
        "value": 423.16,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.25,
        "lon": 50.0,
        "value": 420.55,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.25,
        "lon": 50.25,
        "value": 417.86,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.25,
        "lon": 50.5,
        "value": 414.75,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.25,
        "lon": 50.75,
        "value": 410.59,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.25,
        "lon": 51.0,
        "value": 413.53,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.25,
        "lon": 51.25,
        "value": 400.6,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.25,
        "lon": 51.5,
        "value": 399.6,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.25,
        "lon": 51.75,
        "value": 399.17,
        "location": "United Arab Emirates"
    },
    {
        "lat": 24.25,
        "lon": 52.0,
        "value": 395.68,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.25,
        "lon": 52.25,
        "value": 395.61,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.25,
        "lon": 52.5,
        "value": 395.09,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.25,
        "lon": 52.75,
        "value": 399.0,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.25,
        "lon": 53.0,
        "value": 398.96,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.25,
        "lon": 53.25,
        "value": 399.54,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.25,
        "lon": 53.5,
        "value": 398.08,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.25,
        "lon": 53.75,
        "value": 397.94,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.25,
        "lon": 54.0,
        "value": 397.02,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.25,
        "lon": 54.25,
        "value": 395.99,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.25,
        "lon": 54.5,
        "value": 395.54,
        "location": "United Arab Emirates"
    },
    {
        "lat": 24.25,
        "lon": 54.75,
        "value": 394.18,
        "location": "United Arab Emirates"
    },
    {
        "lat": 24.25,
        "lon": 55.0,
        "value": 394.97,
        "location": "United Arab Emirates"
    },
    {
        "lat": 24.25,
        "lon": 55.25,
        "value": 395.56,
        "location": "United Arab Emirates"
    },
    {
        "lat": 24.0,
        "lon": 47.0,
        "value": 401.81,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.0,
        "lon": 47.25,
        "value": 407.4,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.0,
        "lon": 47.5,
        "value": 408.32,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.0,
        "lon": 47.75,
        "value": 403.04,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.0,
        "lon": 48.0,
        "value": 412.0,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.0,
        "lon": 48.25,
        "value": 416.74,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.0,
        "lon": 48.5,
        "value": 415.34,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.0,
        "lon": 48.75,
        "value": 422.43,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.0,
        "lon": 49.0,
        "value": 429.27,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.0,
        "lon": 49.25,
        "value": 440.17,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.0,
        "lon": 49.5,
        "value": 429.41,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.0,
        "lon": 49.75,
        "value": 424.62,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.0,
        "lon": 50.0,
        "value": 425.42,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.0,
        "lon": 50.25,
        "value": 420.3,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.0,
        "lon": 50.5,
        "value": 415.27,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.0,
        "lon": 50.75,
        "value": 406.33,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.0,
        "lon": 51.0,
        "value": 412.92,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.0,
        "lon": 51.25,
        "value": 401.22,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.0,
        "lon": 51.5,
        "value": 398.13,
        "location": "Saudi Arabia"
    },
    {
        "lat": 24.0,
        "lon": 51.75,
        "value": 399.29,
        "location": "United Arab Emirates"
    },
    {
        "lat": 24.0,
        "lon": 52.0,
        "value": 396.89,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.0,
        "lon": 52.25,
        "value": 399.07,
        "location": "Persian Gulf (Sea)"
    },
    {
        "lat": 24.0,
        "lon": 52.5,
        "value": 396.33,
        "location": "United Arab Emirates"
    },
    {
        "lat": 24.0,
        "lon": 52.75,
        "value": 400.23,
        "location": "United Arab Emirates"
    },
    {
        "lat": 24.0,
        "lon": 53.0,
        "value": 403.91,
        "location": "United Arab Emirates"
    },
    {
        "lat": 24.0,
        "lon": 53.25,
        "value": 400.83,
        "location": "United Arab Emirates"
    },
    {
        "lat": 24.0,
        "lon": 53.5,
        "value": 399.23,
        "location": "United Arab Emirates"
    },
    {
        "lat": 24.0,
        "lon": 53.75,
        "value": 401.52,
        "location": "United Arab Emirates"
    },
    {
        "lat": 24.0,
        "lon": 54.0,
        "value": 398.26,
        "location": "United Arab Emirates"
    },
    {
        "lat": 24.0,
        "lon": 54.25,
        "value": 396.46,
        "location": "United Arab Emirates"
    },
    {
        "lat": 24.0,
        "lon": 54.5,
        "value": 394.19,
        "location": "United Arab Emirates"
    },
    {
        "lat": 24.0,
        "lon": 54.75,
        "value": 394.66,
        "location": "United Arab Emirates"
    },
    {
        "lat": 24.0,
        "lon": 55.0,
        "value": 396.07,
        "location": "United Arab Emirates"
    },
    {
        "lat": 24.0,
        "lon": 55.25,
        "value": 399.58,
        "location": "United Arab Emirates"
    }
];
