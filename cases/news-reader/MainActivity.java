public class MainActivity extends AppCompatActivity {

    private RadioButton radioHome, radioFavorite, radioProfile;
    private RadioGroup radioGroupNavigation;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        EdgeToEdge.enable(this);
        setContentView(R.layout.activity_main);

        initViews();
        setListeners();
        showFragment(new HomeFragment()); // 默认显示首页

        ViewCompat.setOnApplyWindowInsetsListener(findViewById(R.id.main), (v, insets) -> {
            Insets systemBars = insets.getInsets(WindowInsetsCompat.Type.systemBars());
            v.setPadding(systemBars.left, systemBars.top, systemBars.right, systemBars.bottom);
            return insets;
        });
    }

    private void initViews() {
        radioGroupNavigation = findViewById(R.id.radio_group_navigation);
        radioHome = findViewById(R.id.radio_home);
        radioFavorite = findViewById(R.id.radio_favorite);
        radioProfile = findViewById(R.id.radio_profile);
    }

    private void setListeners() {
        radioGroupNavigation.setOnCheckedChangeListener((group, checkedId) -> {
            Fragment fragment = null;
            if (checkedId == R.id.radio_home) {
                fragment = new HomeFragment();
            } else if (checkedId == R.id.radio_favorite) {
                fragment = new FavoriteFragment();
            } else if (checkedId == R.id.radio_profile) {
                fragment = new ProfileFragment();
            }

            if (fragment != null) {
                showFragment(fragment);
            }
        });
    }

    private void showFragment(Fragment fragment) {
        FragmentManager fragmentManager = getSupportFragmentManager();
        FragmentTransaction transaction = fragmentManager.beginTransaction();
        transaction.replace(R.id.content_container, fragment);
        transaction.commit();
    }
}
