```kotlin
@HiltViewModel
class FeatureViewModel @Inject constructor(
    private val getFoo: GetFooUseCase,
) : ViewModel()
```