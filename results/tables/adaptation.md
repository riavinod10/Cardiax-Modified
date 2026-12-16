| Unseen site                       | method                                          |   labels |   acc |   acc_sd |   bal |    f1 |   cov |   cov_sd |   size |   single |   single_acc |
|:----------------------------------|:------------------------------------------------|---------:|------:|---------:|------:|------:|------:|---------:|-------:|---------:|-------------:|
| PTB-XL (Germany)                  | Source only                                     |        0 | 0.663 |  nan     | 0.665 | 0.648 | 0.663 |  nan     |  1.000 |    1.000 |        0.663 |
| PTB-XL (Germany)                  | AdaBN (no labels)                               |        0 | 0.663 |  nan     | 0.674 | 0.653 | 0.663 |  nan     |  1.000 |    1.000 |        0.663 |
| PTB-XL (Germany)                  | Random labels: recalibrate only                 |       10 | 0.663 |    0.000 | 0.665 | 0.648 | 0.865 |    0.109 |  2.029 |    0.376 |        0.601 |
| PTB-XL (Germany)                  | Random labels: case-mix correction              |       10 | 0.671 |    0.009 | 0.667 | 0.656 | 0.882 |    0.132 |  1.997 |    0.349 |        0.772 |
| PTB-XL (Germany)                  | Random labels: head refit                       |       10 | 0.668 |    0.022 | 0.638 | 0.632 | 0.919 |    0.090 |  2.213 |    0.271 |        0.868 |
| PTB-XL (Germany)                  | Random labels: AdaBN + head refit               |       10 | 0.668 |    0.021 | 0.639 | 0.633 | 0.925 |    0.086 |  2.233 |    0.258 |        0.882 |
| PTB-XL (Germany)                  | Entropy-selected labels: head refit             |       10 | 0.649 |    0.000 | 0.662 | 0.639 | 0.649 |    0.000 |  1.000 |    1.000 |        0.649 |
| PTB-XL (Germany)                  | Proposed agent (random labels)                  |       10 | 0.665 |    0.012 | 0.666 | 0.650 | 0.876 |    0.115 |  2.058 |    0.358 |        0.686 |
| PTB-XL (Germany)                  | Proposed agent (half conformal-selected labels) |       10 | 0.662 |    0.017 | 0.647 | 0.620 | 0.662 |    0.017 |  1.000 |    1.000 |        0.662 |
| PTB-XL (Germany)                  | Random labels: recalibrate only                 |       20 | 0.663 |    0.000 | 0.665 | 0.648 | 0.880 |    0.036 |  1.920 |    0.341 |        0.679 |
| PTB-XL (Germany)                  | Random labels: case-mix correction              |       20 | 0.675 |    0.006 | 0.671 | 0.659 | 0.906 |    0.052 |  2.018 |    0.272 |        0.817 |
| PTB-XL (Germany)                  | Random labels: head refit                       |       20 | 0.685 |    0.035 | 0.647 | 0.648 | 0.930 |    0.080 |  2.202 |    0.240 |        0.897 |
| PTB-XL (Germany)                  | Random labels: AdaBN + head refit               |       20 | 0.681 |    0.036 | 0.638 | 0.636 | 0.941 |    0.050 |  2.201 |    0.201 |        0.908 |
| PTB-XL (Germany)                  | Entropy-selected labels: head refit             |       20 | 0.650 |    0.000 | 0.669 | 0.644 | 0.650 |    0.000 |  1.000 |    1.000 |        0.650 |
| PTB-XL (Germany)                  | Proposed agent (random labels)                  |       20 | 0.668 |    0.027 | 0.634 | 0.627 | 0.889 |    0.075 |  1.934 |    0.370 |        0.816 |
| PTB-XL (Germany)                  | Proposed agent (half conformal-selected labels) |       20 | 0.657 |    0.041 | 0.638 | 0.626 | 0.942 |    0.072 |  2.358 |    0.198 |        0.882 |
| PTB-XL (Germany)                  | Random labels: recalibrate only                 |       50 | 0.663 |    0.000 | 0.665 | 0.648 | 0.912 |    0.027 |  2.191 |    0.220 |        0.632 |
| PTB-XL (Germany)                  | Random labels: case-mix correction              |       50 | 0.679 |    0.008 | 0.661 | 0.658 | 0.911 |    0.022 |  1.917 |    0.296 |        0.838 |
| PTB-XL (Germany)                  | Random labels: head refit                       |       50 | 0.713 |    0.010 | 0.658 | 0.671 | 0.870 |    0.068 |  1.541 |    0.542 |        0.839 |
| PTB-XL (Germany)                  | Random labels: AdaBN + head refit               |       50 | 0.713 |    0.013 | 0.658 | 0.670 | 0.861 |    0.067 |  1.504 |    0.566 |        0.830 |
| PTB-XL (Germany)                  | Entropy-selected labels: head refit             |       50 | 0.670 |    0.000 | 0.667 | 0.655 | 0.670 |    0.000 |  1.000 |    1.000 |        0.670 |
| PTB-XL (Germany)                  | Proposed agent (random labels)                  |       50 | 0.712 |    0.012 | 0.658 | 0.670 | 0.865 |    0.070 |  1.524 |    0.556 |        0.834 |
| PTB-XL (Germany)                  | Proposed agent (half conformal-selected labels) |       50 | 0.690 |    0.025 | 0.676 | 0.669 | 0.855 |    0.075 |  1.593 |    0.534 |        0.799 |
| PTB-XL (Germany)                  | Random labels: recalibrate only                 |      100 | 0.663 |    0.000 | 0.665 | 0.648 | 0.921 |    0.017 |  2.279 |    0.185 |        0.614 |
| PTB-XL (Germany)                  | Random labels: case-mix correction              |      100 | 0.684 |    0.003 | 0.666 | 0.663 | 0.936 |    0.021 |  2.113 |    0.181 |        0.892 |
| PTB-XL (Germany)                  | Random labels: head refit                       |      100 | 0.726 |    0.008 | 0.682 | 0.694 | 0.931 |    0.025 |  1.775 |    0.400 |        0.902 |
| PTB-XL (Germany)                  | Random labels: AdaBN + head refit               |      100 | 0.729 |    0.007 | 0.685 | 0.697 | 0.927 |    0.025 |  1.749 |    0.410 |        0.899 |
| PTB-XL (Germany)                  | Entropy-selected labels: head refit             |      100 | 0.642 |    0.000 | 0.636 | 0.624 | 0.642 |    0.000 |  1.000 |    1.000 |        0.642 |
| PTB-XL (Germany)                  | Proposed agent (random labels)                  |      100 | 0.728 |    0.009 | 0.684 | 0.696 | 0.931 |    0.023 |  1.769 |    0.401 |        0.903 |
| PTB-XL (Germany)                  | Proposed agent (half conformal-selected labels) |      100 | 0.717 |    0.015 | 0.685 | 0.691 | 0.922 |    0.053 |  1.786 |    0.419 |        0.892 |
| PTB-XL (Germany)                  | Random labels: recalibrate only                 |      200 | 0.663 |    0.000 | 0.665 | 0.648 | 0.895 |    0.019 |  2.008 |    0.284 |        0.678 |
| PTB-XL (Germany)                  | Random labels: case-mix correction              |      200 | 0.684 |    0.004 | 0.664 | 0.663 | 0.902 |    0.020 |  1.844 |    0.343 |        0.842 |
| PTB-XL (Germany)                  | Random labels: head refit                       |      200 | 0.730 |    0.009 | 0.689 | 0.701 | 0.896 |    0.042 |  1.565 |    0.518 |        0.872 |
| PTB-XL (Germany)                  | Random labels: AdaBN + head refit               |      200 | 0.731 |    0.008 | 0.690 | 0.702 | 0.895 |    0.038 |  1.558 |    0.518 |        0.871 |
| PTB-XL (Germany)                  | Entropy-selected labels: head refit             |      200 | 0.657 |    0.000 | 0.644 | 0.637 | 0.657 |    0.000 |  1.000 |    1.000 |        0.657 |
| PTB-XL (Germany)                  | Proposed agent (random labels)                  |      200 | 0.731 |    0.009 | 0.690 | 0.701 | 0.894 |    0.041 |  1.553 |    0.522 |        0.870 |
| PTB-XL (Germany)                  | Proposed agent (half conformal-selected labels) |      200 | 0.736 |    0.007 | 0.694 | 0.707 | 0.881 |    0.042 |  1.477 |    0.589 |        0.855 |
| Chapman-Shaoxing / Ningbo (China) | Source only                                     |        0 | 0.716 |  nan     | 0.762 | 0.608 | 0.868 |  nan     |  1.345 |    0.669 |        0.831 |
| Chapman-Shaoxing / Ningbo (China) | AdaBN (no labels)                               |        0 | 0.615 |  nan     | 0.729 | 0.512 | 0.775 |  nan     |  1.392 |    0.634 |        0.724 |
| Chapman-Shaoxing / Ningbo (China) | Random labels: recalibrate only                 |       10 | 0.716 |    0.000 | 0.762 | 0.608 | 0.904 |    0.065 |  1.475 |    0.579 |        0.878 |
| Chapman-Shaoxing / Ningbo (China) | Random labels: case-mix correction              |       10 | 0.828 |    0.029 | 0.796 | 0.706 | 0.921 |    0.065 |  1.290 |    0.733 |        0.910 |
| Chapman-Shaoxing / Ningbo (China) | Random labels: head refit                       |       10 | 0.892 |    0.018 | 0.586 | 0.572 | 0.921 |    0.034 |  1.171 |    0.829 |        0.925 |
| Chapman-Shaoxing / Ningbo (China) | Random labels: AdaBN + head refit               |       10 | 0.853 |    0.036 | 0.545 | 0.528 | 0.907 |    0.040 |  1.197 |    0.803 |        0.903 |
| Chapman-Shaoxing / Ningbo (China) | Entropy-selected labels: head refit             |       10 | 0.768 |    0.000 | 0.333 | 0.290 | 0.768 |    0.000 |  1.000 |    1.000 |        0.768 |
| Chapman-Shaoxing / Ningbo (China) | Proposed agent (random labels)                  |       10 | 0.866 |    0.042 | 0.559 | 0.541 | 0.895 |    0.058 |  1.148 |    0.852 |        0.898 |
| Chapman-Shaoxing / Ningbo (China) | Proposed agent (half conformal-selected labels) |       10 | 0.882 |    0.024 | 0.692 | 0.675 | 0.937 |    0.024 |  1.184 |    0.821 |        0.935 |
| Chapman-Shaoxing / Ningbo (China) | Random labels: recalibrate only                 |       20 | 0.716 |    0.000 | 0.762 | 0.608 | 0.910 |    0.048 |  1.487 |    0.566 |        0.883 |
| Chapman-Shaoxing / Ningbo (China) | Random labels: case-mix correction              |       20 | 0.884 |    0.009 | 0.813 | 0.752 | 0.920 |    0.033 |  1.100 |    0.901 |        0.916 |
| Chapman-Shaoxing / Ningbo (China) | Random labels: head refit                       |       20 | 0.901 |    0.019 | 0.622 | 0.606 | 0.935 |    0.020 |  1.149 |    0.871 |        0.939 |
| Chapman-Shaoxing / Ningbo (China) | Random labels: AdaBN + head refit               |       20 | 0.888 |    0.017 | 0.600 | 0.591 | 0.924 |    0.024 |  1.158 |    0.867 |        0.924 |
| Chapman-Shaoxing / Ningbo (China) | Entropy-selected labels: head refit             |       20 | 0.898 |    0.000 | 0.603 | 0.585 | 0.936 |    0.000 |  1.124 |    0.876 |        0.937 |
| Chapman-Shaoxing / Ningbo (China) | Proposed agent (random labels)                  |       20 | 0.899 |    0.015 | 0.626 | 0.612 | 0.916 |    0.025 |  1.065 |    0.935 |        0.917 |
| Chapman-Shaoxing / Ningbo (China) | Proposed agent (half conformal-selected labels) |       20 | 0.881 |    0.039 | 0.716 | 0.669 | 0.947 |    0.047 |  1.504 |    0.575 |        0.956 |
| Chapman-Shaoxing / Ningbo (China) | Random labels: recalibrate only                 |       50 | 0.716 |    0.000 | 0.762 | 0.608 | 0.886 |    0.044 |  1.401 |    0.628 |        0.854 |
| Chapman-Shaoxing / Ningbo (China) | Random labels: case-mix correction              |       50 | 0.898 |    0.013 | 0.793 | 0.773 | 0.920 |    0.035 |  1.097 |    0.911 |        0.919 |
| Chapman-Shaoxing / Ningbo (China) | Random labels: head refit                       |       50 | 0.908 |    0.015 | 0.705 | 0.710 | 0.925 |    0.025 |  1.076 |    0.937 |        0.925 |
| Chapman-Shaoxing / Ningbo (China) | Random labels: AdaBN + head refit               |       50 | 0.896 |    0.018 | 0.681 | 0.692 | 0.918 |    0.022 |  1.070 |    0.936 |        0.919 |
| Chapman-Shaoxing / Ningbo (China) | Entropy-selected labels: head refit             |       50 | 0.917 |    0.000 | 0.636 | 0.666 | 0.951 |    0.000 |  1.099 |    0.903 |        0.953 |
| Chapman-Shaoxing / Ningbo (China) | Proposed agent (random labels)                  |       50 | 0.905 |    0.014 | 0.723 | 0.710 | 0.911 |    0.012 |  1.014 |    0.986 |        0.910 |
| Chapman-Shaoxing / Ningbo (China) | Proposed agent (half conformal-selected labels) |       50 | 0.892 |    0.046 | 0.722 | 0.734 | 0.906 |    0.038 |  1.049 |    0.953 |        0.910 |
| Chapman-Shaoxing / Ningbo (China) | Random labels: recalibrate only                 |      100 | 0.716 |    0.000 | 0.762 | 0.608 | 0.872 |    0.038 |  1.361 |    0.659 |        0.838 |
| Chapman-Shaoxing / Ningbo (China) | Random labels: case-mix correction              |      100 | 0.916 |    0.005 | 0.790 | 0.799 | 0.921 |    0.008 |  1.012 |    0.988 |        0.920 |
| Chapman-Shaoxing / Ningbo (China) | Random labels: head refit                       |      100 | 0.930 |    0.008 | 0.745 | 0.777 | 0.930 |    0.008 |  1.000 |    1.000 |        0.930 |
| Chapman-Shaoxing / Ningbo (China) | Random labels: AdaBN + head refit               |      100 | 0.923 |    0.013 | 0.728 | 0.760 | 0.924 |    0.013 |  1.002 |    0.998 |        0.924 |
| Chapman-Shaoxing / Ningbo (China) | Entropy-selected labels: head refit             |      100 | 0.896 |    0.000 | 0.579 | 0.617 | 0.939 |    0.000 |  1.137 |    0.866 |        0.942 |
| Chapman-Shaoxing / Ningbo (China) | Proposed agent (random labels)                  |      100 | 0.930 |    0.007 | 0.761 | 0.785 | 0.930 |    0.007 |  1.000 |    1.000 |        0.930 |
| Chapman-Shaoxing / Ningbo (China) | Proposed agent (half conformal-selected labels) |      100 | 0.936 |    0.003 | 0.773 | 0.798 | 0.936 |    0.003 |  1.000 |    1.000 |        0.936 |
| Chapman-Shaoxing / Ningbo (China) | Random labels: recalibrate only                 |      200 | 0.716 |    0.000 | 0.762 | 0.608 | 0.897 |    0.013 |  1.422 |    0.606 |        0.864 |
| Chapman-Shaoxing / Ningbo (China) | Random labels: case-mix correction              |      200 | 0.916 |    0.006 | 0.792 | 0.798 | 0.920 |    0.008 |  1.009 |    0.991 |        0.919 |
| Chapman-Shaoxing / Ningbo (China) | Random labels: head refit                       |      200 | 0.935 |    0.003 | 0.787 | 0.809 | 0.935 |    0.003 |  1.000 |    1.000 |        0.935 |
| Chapman-Shaoxing / Ningbo (China) | Random labels: AdaBN + head refit               |      200 | 0.934 |    0.003 | 0.782 | 0.804 | 0.934 |    0.003 |  1.000 |    1.000 |        0.934 |
| Chapman-Shaoxing / Ningbo (China) | Entropy-selected labels: head refit             |      200 | 0.903 |    0.000 | 0.573 | 0.595 | 0.944 |    0.000 |  1.127 |    0.875 |        0.948 |
| Chapman-Shaoxing / Ningbo (China) | Proposed agent (random labels)                  |      200 | 0.933 |    0.004 | 0.782 | 0.799 | 0.933 |    0.004 |  1.000 |    1.000 |        0.933 |
| Chapman-Shaoxing / Ningbo (China) | Proposed agent (half conformal-selected labels) |      200 | 0.939 |    0.005 | 0.786 | 0.812 | 0.939 |    0.005 |  1.000 |    1.000 |        0.939 |
| Georgia (USA)                     | Source only                                     |        0 | 0.761 |  nan     | 0.763 | 0.759 | 0.769 |  nan     |  1.017 |    0.983 |        0.766 |
| Georgia (USA)                     | AdaBN (no labels)                               |        0 | 0.768 |  nan     | 0.771 | 0.766 | 0.776 |  nan     |  1.018 |    0.982 |        0.773 |
| Georgia (USA)                     | Random labels: recalibrate only                 |       10 | 0.761 |    0.000 | 0.763 | 0.759 | 0.949 |    0.069 |  2.005 |    0.365 |        0.916 |
| Georgia (USA)                     | Random labels: case-mix correction              |       10 | 0.751 |    0.007 | 0.754 | 0.749 | 0.947 |    0.080 |  2.045 |    0.353 |        0.915 |
| Georgia (USA)                     | Random labels: head refit                       |       10 | 0.651 |    0.083 | 0.653 | 0.627 | 0.917 |    0.168 |  2.544 |    0.114 |        0.475 |
| Georgia (USA)                     | Random labels: AdaBN + head refit               |       10 | 0.655 |    0.083 | 0.656 | 0.631 | 0.919 |    0.167 |  2.562 |    0.108 |        0.479 |
| Georgia (USA)                     | Entropy-selected labels: head refit             |       10 | 0.628 |    0.000 | 0.571 | 0.484 | 0.634 |    0.000 |  1.022 |    0.978 |        0.638 |
| Georgia (USA)                     | Proposed agent (random labels)                  |       10 | 0.764 |    0.005 | 0.765 | 0.761 | 0.945 |    0.079 |  1.988 |    0.374 |        0.912 |
| Georgia (USA)                     | Proposed agent (half conformal-selected labels) |       10 | 0.745 |    0.044 | 0.738 | 0.728 | 0.753 |    0.044 |  1.017 |    0.983 |        0.749 |
| Georgia (USA)                     | Random labels: recalibrate only                 |       20 | 0.761 |    0.000 | 0.763 | 0.759 | 0.908 |    0.058 |  1.533 |    0.583 |        0.879 |
| Georgia (USA)                     | Random labels: case-mix correction              |       20 | 0.765 |    0.013 | 0.762 | 0.760 | 0.890 |    0.030 |  1.423 |    0.645 |        0.861 |
| Georgia (USA)                     | Random labels: head refit                       |       20 | 0.747 |    0.027 | 0.741 | 0.736 | 0.886 |    0.105 |  1.571 |    0.559 |        0.850 |
| Georgia (USA)                     | Random labels: AdaBN + head refit               |       20 | 0.751 |    0.028 | 0.745 | 0.740 | 0.882 |    0.103 |  1.521 |    0.588 |        0.849 |
| Georgia (USA)                     | Entropy-selected labels: head refit             |       20 | 0.634 |    0.000 | 0.577 | 0.489 | 0.638 |    0.000 |  1.020 |    0.980 |        0.641 |
| Georgia (USA)                     | Proposed agent (random labels)                  |       20 | 0.755 |    0.026 | 0.755 | 0.748 | 0.849 |    0.088 |  1.303 |    0.743 |        0.828 |
| Georgia (USA)                     | Proposed agent (half conformal-selected labels) |       20 | 0.757 |    0.019 | 0.755 | 0.751 | 0.884 |    0.062 |  1.511 |    0.603 |        0.854 |
| Georgia (USA)                     | Random labels: recalibrate only                 |       50 | 0.761 |    0.000 | 0.763 | 0.759 | 0.915 |    0.024 |  1.513 |    0.579 |        0.885 |
| Georgia (USA)                     | Random labels: case-mix correction              |       50 | 0.770 |    0.004 | 0.763 | 0.764 | 0.918 |    0.028 |  1.570 |    0.561 |        0.884 |
| Georgia (USA)                     | Random labels: head refit                       |       50 | 0.756 |    0.019 | 0.745 | 0.746 | 0.898 |    0.028 |  1.488 |    0.576 |        0.858 |
| Georgia (USA)                     | Random labels: AdaBN + head refit               |       50 | 0.760 |    0.019 | 0.750 | 0.751 | 0.900 |    0.027 |  1.483 |    0.574 |        0.863 |
| Georgia (USA)                     | Entropy-selected labels: head refit             |       50 | 0.747 |    0.000 | 0.746 | 0.738 | 0.756 |    0.000 |  1.020 |    0.980 |        0.751 |
| Georgia (USA)                     | Proposed agent (random labels)                  |       50 | 0.775 |    0.004 | 0.769 | 0.768 | 0.908 |    0.023 |  1.520 |    0.570 |        0.875 |
| Georgia (USA)                     | Proposed agent (half conformal-selected labels) |       50 | 0.758 |    0.027 | 0.748 | 0.746 | 0.885 |    0.052 |  1.420 |    0.650 |        0.857 |
| Georgia (USA)                     | Random labels: recalibrate only                 |      100 | 0.761 |    0.000 | 0.763 | 0.759 | 0.918 |    0.035 |  1.549 |    0.562 |        0.887 |
| Georgia (USA)                     | Random labels: case-mix correction              |      100 | 0.762 |    0.006 | 0.754 | 0.756 | 0.911 |    0.021 |  1.489 |    0.599 |        0.877 |
| Georgia (USA)                     | Random labels: head refit                       |      100 | 0.760 |    0.004 | 0.750 | 0.753 | 0.913 |    0.027 |  1.504 |    0.549 |        0.880 |
| Georgia (USA)                     | Random labels: AdaBN + head refit               |      100 | 0.764 |    0.007 | 0.753 | 0.756 | 0.912 |    0.029 |  1.483 |    0.565 |        0.883 |
| Georgia (USA)                     | Entropy-selected labels: head refit             |      100 | 0.674 |    0.000 | 0.643 | 0.633 | 0.688 |    0.000 |  1.027 |    0.973 |        0.680 |
| Georgia (USA)                     | Proposed agent (random labels)                  |      100 | 0.762 |    0.007 | 0.752 | 0.754 | 0.907 |    0.026 |  1.462 |    0.587 |        0.877 |
| Georgia (USA)                     | Proposed agent (half conformal-selected labels) |      100 | 0.771 |    0.008 | 0.762 | 0.763 | 0.909 |    0.035 |  1.533 |    0.559 |        0.878 |
| Georgia (USA)                     | Random labels: recalibrate only                 |      200 | 0.761 |    0.000 | 0.763 | 0.759 | 0.909 |    0.019 |  1.474 |    0.601 |        0.879 |
| Georgia (USA)                     | Random labels: case-mix correction              |      200 | 0.769 |    0.004 | 0.765 | 0.764 | 0.915 |    0.020 |  1.500 |    0.591 |        0.883 |
| Georgia (USA)                     | Random labels: head refit                       |      200 | 0.776 |    0.008 | 0.769 | 0.769 | 0.906 |    0.028 |  1.432 |    0.599 |        0.884 |
| Georgia (USA)                     | Random labels: AdaBN + head refit               |      200 | 0.777 |    0.010 | 0.770 | 0.771 | 0.902 |    0.026 |  1.403 |    0.622 |        0.880 |
| Georgia (USA)                     | Entropy-selected labels: head refit             |      200 | 0.783 |    0.000 | 0.776 | 0.776 | 0.788 |    0.000 |  1.011 |    0.989 |        0.786 |
| Georgia (USA)                     | Proposed agent (random labels)                  |      200 | 0.776 |    0.008 | 0.769 | 0.770 | 0.901 |    0.027 |  1.404 |    0.621 |        0.880 |
| Georgia (USA)                     | Proposed agent (half conformal-selected labels) |      200 | 0.783 |    0.010 | 0.781 | 0.779 | 0.888 |    0.031 |  1.339 |    0.686 |        0.869 |